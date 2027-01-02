# how a person would actually say it (captions follow this; the visuals still key off the original line)
CONTRACT=[('does not','doesn\'t'),('did not','didn\'t'),('do not','don\'t'),('Do not','Don\'t'),('was not','wasn\'t'),('is not','isn\'t'),('could not','couldn\'t'),('cannot','can\'t'),('You are','You\'re'),('you are','you\'re'),('He is','He\'s'),('he is','he\'s'),('That is','That\'s'),('that is','that\'s'),('would have','would\'ve'),('would not','wouldn\'t'),('He would','He\'d'),('they are','they\'re'),('There is','There\'s')]
REWRITE={'And one more':'And in that same pile... was lunch.','Now meet':'So, meet Leonardo Notarbartolo. An Italian diamond merchant. Friendly. Totally forgettable.',
'Which means':'Which means he can stroll down there whenever he likes, smile at the guard, and take a good look around.',
'Because Leonardo':'Because here\'s the thing. Leonardo isn\'t really a diamond merchant. He\'s a thief from Turin.',
'First problem':'First problem: the magnetic field. Open that door, the two halves separate, and the alarm screams.',
'They covered it':'So they just... covered it with tape.',
'And then, there was':'And just like that, there\'s nothing left between them and the boxes.',
'The plan was simple':'Now, the plan was simple. Take every scrap from the job, and burn it somewhere far away.',
'A half eaten':'A half eaten salami sandwich. Remember it?'}
def say_for(text):
    out=next((v for s,v in REWRITE.items() if text.startswith(s)),text)
    for a,b in CONTRACT: out=out.replace(a,b)
    return out
