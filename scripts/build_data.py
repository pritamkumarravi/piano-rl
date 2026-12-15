import json, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SYSTEM='Write executable Strudel code only, without Markdown fences. Use numeric MIDI pitches with note("...").s("piano"). One cycle is four beats. Patterns loop; do not add a scheduler or tempo setting. Allowed functions: note, stack; allowed methods: s, rev, fast, slow. Rests are ~. Use only the supplied musical material.'
rng=random.Random(42)
seen=set()
for split,count in [('train',256),('validation',32),('test',32)]:
 rows=[]
 for i in range(count):
  while True:
   pitches=tuple(rng.sample(range(48,85),4))
   if pitches not in seen: seen.add(pitches); break
  family=i%4
  expr=' '.join(map(str,pitches))
  base=f'note("{expr}").s("piano")'
  if family==0:
   prompt=f'Play MIDI pitches {list(pitches)} in order, equally spaced across one cycle, using piano.'
   code=base; ordered=pitches
  elif family==1:
   prompt=f'Play the reverse of MIDI pitches {list(pitches)}, equally spaced across one cycle, using piano.'
   code=base+'.rev()'; ordered=tuple(reversed(pitches))
  elif family==2:
   shift=rng.choice([-12,-7,5,7,12]); ordered=tuple(p+shift for p in pitches)
   prompt=f'Transpose MIDI pitches {list(pitches)} by {shift} semitones. Play the resulting notes in order, equally spaced across one cycle, using piano.'
   code=f'note("{" ".join(map(str,ordered))}").s("piano")'
  else:
   ordered=pitches
   events=[{'onset_beats':j,'duration_beats':1,'pitch':p} for j,p in enumerate(pitches)]
   prompt='Reconstruct these MIDI events as a one-cycle looping piano pattern: '+json.dumps(events)
   code=base
  expected=[{'start':j/4,'end':(j+1)/4,'pitch':p,'instrument':'piano'} for j,p in enumerate(ordered)]
  rows.append({'id':f'{split}-{i:04d}','family':['sequence','reverse','transpose','midi_to_strudel'][family],'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':prompt},{'role':'assistant','content':code}],'expected':expected})
 (ROOT/'data'/f'{split}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
print('Built 256 train / 32 validation / 32 test examples; disjoint source pitch tuples; seed 42.')
