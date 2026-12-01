/** Instantaneous velocity of the actual piecewise-linear position curve at phase t.
 * At a knot take the right derivative; at the terminal key the left derivative.
 */
export function signedVelocity(times, positions, t, out=[0,0,0]) {
  if (times.length<2 || positions.length!==times.length*3 || !Number.isFinite(t)) {
    out[0]=out[1]=out[2]=0;return out;
  }
  let lo=0,hi=times.length;
  while(lo<hi) {
    const m=(lo+hi)>>>1;
    if(times[m]<=t)lo=m+1;
    else hi=m;
  }
  const end=Math.min(times.length-1,Math.max(1,lo)), start=end-1;
  const dt=times[end]-times[start];
  const scale=dt>0?1/dt:0;
  for(let i=0;i<3;i++)out[i]=(positions[end*3+i]-positions[start*3+i])*scale;
  return out;
}
