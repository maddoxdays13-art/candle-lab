"""Publisher gateway: the ONLY path content takes out of the town. Approval-gated; real platforms plug in as backends."""
import time

from .config import PLATFORMS


class DryRunBackend:
    """Pretends to publish. No network, no account access."""
    dry_run = True

    def publish(self, post):
        return f"dryrun://{post['platform']}/{post['id']}"


class Publisher:
    def __init__(self, store, bus, require_approval=True, backends=None):
        self.s, self.bus, self.require_approval = store, bus, require_approval
        self.backends = backends or {p: DryRunBackend() for p in PLATFORMS}

    def submit(self, district, platform, title, caption, script, asset_spec, qa_score):
        status = "pending_approval" if self.require_approval else "approved"
        cur = self.s.exec(
            "INSERT INTO posts(ts,district,platform,title,caption,script,asset_spec,qa_score,status) VALUES(?,?,?,?,?,?,?,?,?)",
            (time.time(), district, platform, title, caption, script, asset_spec, qa_score, status))
        return cur.lastrowid

    def approve(self, post_id):
        r = self.s.exec("UPDATE posts SET status='approved', approved_at=? WHERE id=? AND status='pending_approval'",
                        (time.time(), post_id))
        return r.rowcount == 1

    def reject(self, post_id):
        r = self.s.exec("UPDATE posts SET status='rejected' WHERE id=? AND status='pending_approval'", (post_id,))
        return r.rowcount == 1

    def publish_due(self):
        """Publish approved posts only. Anything not explicitly approved can never leave."""
        done = []
        for p in self.s.q("SELECT * FROM posts WHERE status='approved' ORDER BY id"):
            backend = self.backends[p["platform"]]
            url = backend.publish(p)
            self.s.exec("UPDATE posts SET status='published', published_at=?, url=?, dry_run=? WHERE id=?",
                        (time.time(), url, 1 if backend.dry_run else 0, p["id"]))
            self.bus.send("Postmaster", "Mayor", p["district"], "publish",
                          f"{'[dry-run] ' if backend.dry_run else ''}Published to {p['platform']}: {p['title']}")
            done.append(p["id"])
        return done

    def pending(self):
        return self.s.q("SELECT * FROM posts WHERE status='pending_approval' ORDER BY id")
