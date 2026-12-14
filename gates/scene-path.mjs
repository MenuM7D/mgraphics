// Where a composition file actually is, given whatever a caller passed.
//
// This used to be one hardcoded absolute path with path.join(dir, scene) on top of it, so an absolute scene came out
// mangled ("/downloads/.../downloads/...") and a caller on another machine got a file that never existed. The rule is
// small enough to state: an absolute path is used exactly as given, a relative name is joined onto the default.
import path from "node:path";

export function resolveScene(scene, defaultDir) {
  if (!scene) throw new Error("no scene was given");
  if (path.isAbsolute(scene)) return {file: scene, how: "absolute path, used as given"};
  return {file: path.join(defaultDir, scene), how: "relative name, joined onto " + defaultDir};
}
