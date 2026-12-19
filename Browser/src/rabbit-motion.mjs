import {CONFIG,launchVelocity} from './mechanics.mjs';

export const RABBIT_ASSET='Rabbit-Jump-Motions.glb';
export const RABBIT_CLIPS=['Idle','Charge','JumpShort','JumpMedium','JumpPower'];
const maxV=launchVelocity(CONFIG.maximum).x;
const unit=v=>Math.max(0,Math.min(1,v));
export function beginVisualJump(vx) {
  const strength=unit((vx/maxV*CONFIG.maximum-CONFIG.minimum)/(CONFIG.maximum-CONFIG.minimum));
  return {key:strength>=.8?'JumpPower':strength>=.4?'JumpMedium':'JumpShort',v:Math.max(.001,vx)};
}
export function sampleFlight(jump,vy,meta) {
  const phase=Math.min(.99,unit((jump.v-vy)/(2*jump.v)));
  return meta.takeoff+phase*(meta.contact-meta.takeoff);
}
export function inPlaceTracks(tracks) {
  // The actual route owns translation. Keep authored rotations, body offsets and morphs.
  return tracks.filter(track=>track.name!=='Root.position');
}
