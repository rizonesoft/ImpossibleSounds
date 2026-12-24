// osascript -l JavaScript play.js <name>...: the system finds each sound by its name and plays it to its end
ObjC.import('AppKit');
function run(names) {
  return names.map(name => {
    const sound = $.NSSound.soundNamed(name);
    if (sound.isNil()) throw new Error(`the system does not know ${name}`);
    const long = sound.duration, began = Date.now();
    if (!sound.play) throw new Error(`the system does not play ${name}`);
    while (sound.isPlaying && Date.now() - began < 20000) $.NSRunLoop.currentRunLoop.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(0.02));
    return `${name}|${long}|${(Date.now() - began) / 1000}`;
  }).join('\n');
}
