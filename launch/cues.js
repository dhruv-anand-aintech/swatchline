// Frame numbers at 60 fps. Animation and Foley share this schedule.
const cues = {
  codes: [
    {text:'186 C', name:'Crimson Red', first:12, interval:14},
    {text:'286 U', name:'Royal Blue', first:163, interval:5},
    {text:'14-4812 TCX', name:'Aqua Splash', first:277, interval:5},
    {text:'18-3838 TPG', name:'Ultra Violet', first:391, interval:5},
    {text:'11-4201 TPG', name:'Cloud Dancer'},
    {text:'123 C', name:'Golden Yellow'},
    {text:'327 U', name:'Teal'},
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
