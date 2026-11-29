export const rad=x=>x*Math.PI/180;
export const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
export const identity=()=>[0,0,0,1];
export const mul=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
export const inv=q=>[-q[0],-q[1],-q[2],q[3]];
export const axis=(x,y,z,a)=>[x*Math.sin(a/2),y*Math.sin(a/2),z*Math.sin(a/2),Math.cos(a/2)];
export const view=(yaw,pitch)=>mul(axis(0,1,0,yaw),axis(1,0,0,pitch));
export function sensor(alpha,beta,gamma,screen=0){return mul(mul(mul(mul(axis(0,1,0,rad(alpha)),axis(1,0,0,rad(beta))),axis(0,0,1,-rad(gamma))),axis(1,0,0,-Math.PI/2)),axis(0,0,1,-rad(screen)));}
export function slerp(a,b,t){let d=a.reduce((s,x,i)=>s+x*b[i],0);if(d<0){b=b.map(x=>-x);d=-d;}d=clamp(d,-1,1);if(d>.9995){const v=a.map((x,i)=>x+(b[i]-x)*t),n=Math.hypot(...v);return v.map(x=>x/n);}const th=Math.acos(d),s=Math.sin(th);return a.map((x,i)=>(Math.sin((1-t)*th)*x+Math.sin(t*th)*b[i])/s);}
export function rotate(q,v){return mul(mul(q,[...v,0]),inv(q)).slice(0,3);}
export function project(ray,mode,eye=0){const [x,y,z]=ray;const lon=Math.atan2(x,-z),lat=Math.asin(clamp(y,-1,1));let u=.5+lon/(mode.startsWith('180')?Math.PI:2*Math.PI),v=.5-lat/Math.PI;if(mode.startsWith('fish')){const a=Math.acos(clamp(-z,-1,1)),r=a/Math.PI,l=Math.hypot(x,y);u=.5+(l?x/l*r:0);v=.5-(l?y/l*r:0);}if(u<0||u>1||v<0||v>1||mode.startsWith('fish')&&z>0)return null;if(mode.endsWith('sbs'))u=(u+eye)/2;if(mode.endsWith('tb'))v=(v+eye)/2;return [u,v];}
