// osascript -l JavaScript play.js <name>...: the system finds each sound by its name and plays it to its end
ObjC.import('AppKit');
let ended;     // what the system says when a sound is over: "true" when it was played to its end, "false" when it was cut off
ObjC.registerSubclass({name: 'Ended', methods: {'sound:didFinishPlaying:': {types: ['void', ['id', 'bool']], implementation: (sound, whole) => { ended = String(Boolean(whole)); }}}});
function run(names) {
  return names.map(name => {
    const sound = $.NSSound.soundNamed(name);
    if (sound.isNil()) throw new Error(`the system does not know ${name}`);
    const long = sound.duration, began = Date.now(), end = $.Ended.alloc.init;
    ended = 'never';
    sound.delegate = end;
    if (!sound.play) throw new Error(`the system does not play ${name}`);
    while (ended === 'never' && Date.now() - began < (long + 5) * 1000) $.NSRunLoop.currentRunLoop.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(0.02));
    return `${name}|${long}|${(Date.now() - began) / 1000}|${ended}`;
  }).join('\n');
}
