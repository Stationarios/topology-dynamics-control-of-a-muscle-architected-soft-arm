/* Same axisymmetric angular subsystem as model.py; no external dependencies. */
(function(root){
  'use strict';
  const defaults={inertia_ratio:2,omega3:20,perturbation:1,damping:0,axial_torque:0,dt:.005,duration:2};
  function exact(t,p){
    const r=p.inertia_ratio,g=p.damping,q=p.axial_torque;
    let z,I;
    if(g===0){z=p.omega3+q*t/r;I=p.omega3*t+.5*q*t*t/r;}
    else{
      const x=g*t/r,one=-Math.expm1(-x),steady=q/g;
      const phi=Math.abs(x)<1e-4?x/2-x*x/6+x*x*x/24-x**4/120:1-one/x;
      z=p.omega3+(steady-p.omega3)*one;
      I=p.omega3*t+(steady-p.omega3)*t*phi;
    }
    const phase=(r-1)*I,amp=p.perturbation*Math.exp(-g*t);
    return [amp*Math.cos(phase),amp*Math.sin(phase),z];
  }
  function source(w,h,p){const [x,y,z]=w,b=p.inertia_ratio-1,g=p.damping;return [x+h*(-b*y*z-g*x),y+h*(b*x*z-g*y),z+h*(p.axial_torque-g*z)/p.inertia_ratio];}
  function midpoint(w,h,p){
    const r=p.inertia_ratio,g=p.damping;
    const z=((1-h*g/(2*r))*w[2]+h*p.axial_torque/r)/(1+h*g/(2*r));
    const a=1+h*g/2,c=h*(r-1)*(w[2]+z)/4,u=(1-h*g/2)*w[0]-c*w[1],v=c*w[0]+(1-h*g/2)*w[1];
    return [(a*u-c*v)/(a*a+c*c),(c*u+a*v)/(a*a+c*c),z];
  }
  const energy=(w,p)=>(w[0]*w[0]+w[1]*w[1]+p.inertia_ratio*w[2]*w[2])/2;
  function run(p){
    for(const v of Object.values(p))if(!Number.isFinite(v))throw Error('Enter finite parameter values.');
    if(p.inertia_ratio<=0||p.perturbation<=0||p.damping<0||p.dt<=0||p.duration<=0)throw Error('Inertia ratio, perturbation, time step and duration must be positive; damping must be nonnegative.');
    const n=Math.ceil(p.duration/p.dt);
    if(n>200000)throw Error(`${n.toLocaleString()} steps requested. Increase dt or shorten duration to stay within 200,000 steps.`);
    if(!exact(p.duration,p).every(Number.isFinite)||!Number.isFinite(energy([p.perturbation,0,p.omega3],p)))throw Error('Parameters exceed the numerical range. Reduce the spin, load, inertia ratio or duration.');
    const stride=Math.max(1,Math.ceil(n/1200)),traces={},stats={};
    const E0=energy([p.perturbation,0,p.omega3],p);
    const point=(t,w)=>({t,w:[...w],amp:Math.hypot(w[0],w[1]),energy:energy(w,p)/E0});
    for(const [name,fn] of [['source',source],['midpoint',midpoint]]){
      let w=[p.perturbation,0,p.omega3],t=0,status='completed';const data=[point(t,w)];
      for(let i=0;i<n;i++){
        const h=Math.min(p.dt,p.duration-t),next=fn(w,h,p);
        if(next.some(x=>!Number.isFinite(x)||Math.abs(x)>1e100)){status='stopped at divergence limit';break;}
        w=next;t=Math.min((i+1)*p.dt,p.duration);
        if((i+1)%stride===0||i===n-1)data.push(point(t,w));
      }
      if(data[data.length-1].t!==t)data.push(point(t,w));
      traces[name]=data;const ref=exact(t,p),den=Math.hypot(ref[0],ref[1]);
      stats[name]={...point(t,w),status,transverseError:Math.hypot(w[0]-ref[0],w[1]-ref[1]),
                   relativeTransverseError:den>1e-100?Math.hypot(w[0]-ref[0],w[1]-ref[1])/den:null};
    }
    traces.exact=[];
    for(let i=0;i<=1200;i++){const t=p.duration*i/1200;traces.exact.push(point(t,exact(t,p)));}
    stats.exact=point(p.duration,exact(p.duration,p));
    return {traces,stats,steps:n};
  }
  const api={defaults,exact,source,midpoint,energy,run};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.RotationModel=api;
})(typeof globalThis!=='undefined'?globalThis:this);
