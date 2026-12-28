// Frame numbers at 60 fps. Animation and Foley share this schedule.
const cues = {
  codes: [
    {text:'Orange 021 C', name:'Orange 021', first:12, interval:6},
    {text:'Reflex Blue U', name:'Reflex Blue', first:163, interval:5},
    {text:'14-4812 TCX', name:'Aqua Splash', first:277, interval:5},
    {text:'19-4052 TPG', name:'Classic Blue', first:391, interval:5},
    {text:'11-4201 TPG', name:'Cloud Dancer'},
    {text:'Red 032 C', name:'Red 032'},
    {text:'Process Blue U', name:'Process Blue'},
    {text:'18-1750 TPG', name:'Viva Magenta'}
  ],
  rowFirst: 496,
  rowInterval: 16,
  chip: 116,
  ink: 263,
  highlight: 377,
  list: 491,
  select: 640,
  end: 705,
  flips: [
    {frame:747, mode:'Underline'},
    {frame:801, mode:'Ink'},
    {frame:855, mode:'Highlight'}
  ],
  groups: [[0,5],[3,6],[1,4],[2,7]],
  duration: 930
}
