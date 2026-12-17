"""Publisher gateway: the ONLY path content takes out of the town. Approval-gated; real platforms plug in as backends."""
import json
import os
import shutil
import time

from .config import PLATFORMS


class DryRunBackend:
    """Pretends to publish. No network, no account access."""
    dry_run = True

    def publish(self, post):
        return f"dryrun://{post['platform']}/{post['id']}"


class ManualBackend:
    """Free mode. Writes a ready-to-upload folder (media + caption); you post it by hand, then mark it posted."""
    dry_run = False
    manual = True

    def __init__(self, out_dir):
        self.out_dir = out_dir

    def publish(self, post):
        d = os.path.join(self.out_dir, "ready", f"{post['id']}-{post['platform']}")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "caption.txt"), "w") as f:
            f.write(f"{post['title']}\n\n{post['caption']}\n")
        try:
            for m in json.loads(post["asset_spec"] or "{}").get("media", []):
                if os.path.exists(m):
                    shutil.copy(m, d)
        except (ValueError, AttributeError):
            pass
        return d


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
            if getattr(backend, "manual", False):
                self.s.exec("UPDATE posts SET status='ready_to_post', url=?, dry_run=0 WHERE id=?", (url, p["id"]))
                self.bus.send("Postmaster", "Mayor", p["district"], "ready",
                              f"Ready to upload by hand to {p['platform']}: {p['title']}")
                done.append(p["id"])
                continue
            self.s.exec("UPDATE posts SET status='published', published_at=?, url=?, dry_run=? WHERE id=?",
                        (time.time(), url, 1 if backend.dry_run else 0, p["id"]))
            self.bus.send("Postmaster", "Mayor", p["district"], "publish",
                          f"{'[dry-run] ' if backend.dry_run else ''}Published to {p['platform']}: {p['title']}")
            done.append(p["id"])
        return done

    def pending(self):
        return self.s.q("SELECT * FROM posts WHERE status='pending_approval' ORDER BY id")

    def ready(self):
        return self.s.q("SELECT * FROM posts WHERE status='ready_to_post' ORDER BY id")

    def mark_posted(self, post_id, url=""):
        r = self.s.exec("UPDATE posts SET status='published', published_at=?, url=? WHERE id=? AND status='ready_to_post'",
                        (time.time(), url or "(posted by hand)", post_id))
        if r.rowcount:
            p = self.s.one("SELECT * FROM posts WHERE id=?", (post_id,))
            self.bus.send("Postmaster", "Mayor", p["district"], "publish", f"Posted to {p['platform']}: {p['title']}")
        return r.rowcount == 1

    def record_metrics(self, post_id, views=0, likes=0, comments=0):
        if not self.s.one("SELECT id FROM posts WHERE id=?", (post_id,)):
            return False
        self.s.exec("INSERT INTO metrics(post_id,ts,views,likes,comments) VALUES(?,?,?,?,?)",
                    (post_id, time.time(), int(views), int(likes), int(comments)))
        return True
