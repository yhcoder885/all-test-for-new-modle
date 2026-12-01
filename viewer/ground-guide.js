import * as THREE from 'three';

/** Real 1 m stage lines; the translation is the character's actual root travel. */
export function createGroundGuide(scene, floor) {
  const travel={value:new THREE.Vector2()};
  const material=new THREE.ShaderMaterial({
    transparent:true, depthWrite:false, toneMapped:false,
    uniforms:{travel, tint:{value:new THREE.Color('#77708d')}},
    vertexShader:`
      varying vec2 vXZ;
      void main() {
        vec3 p=(modelMatrix*vec4(position,1.)).xyz;
        vXZ=p.xz;
        gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
      }`,
    fragmentShader:`
      uniform vec2 travel;
      uniform vec3 tint;
      varying vec2 vXZ;
      float lines(vec2 p) {
        vec2 a=max(fwidth(p),vec2(0.002));
        vec2 d=abs(fract(p+0.5)-0.5)/a;
        return 1.0-smoothstep(0.28,1.24,min(d.x,d.y));
      }
      void main() {
        vec2 world=vXZ+travel;
        float major=lines(world);
        float minor=lines(world*4.0);
        float edge=1.0-smoothstep(1.10,3.30,length(vXZ*vec2(.80,1.0)));
        gl_FragColor=vec4(tint,(0.12*major+0.033*minor)*edge);
        #include <colorspace_fragment>
      }`,
  });
  const mesh=new THREE.Mesh(new THREE.PlaneGeometry(9,9),material);
  mesh.rotation.x=-Math.PI/2;
  mesh.position.y=floor-.003; mesh.renderOrder=-9;
  scene.add(mesh);
  let x=0,z=0,vx=0,vz=0;
  return {
    setPosition(nx,nz) { x=nx;z=nz;vx=vz=0;travel.value.set(x%1,z%1); },
    advance(targetX,targetZ,dt) {
      if (dt<=0) return;
      const a=1-Math.exp(-dt/.078);
      vx+=(targetX-vx)*a;vz+=(targetZ-vz)*a;
      x+=vx*dt;z+=vz*dt;travel.value.set(x%1,z%1);
    },
    view(enabled) { mesh.visible=Boolean(enabled); },
    summary() { return {translation:[x,z],speed:Math.hypot(vx,vz),majorMeters:1}; },
    dispose() { scene.remove(mesh);mesh.geometry.dispose();material.dispose(); },
  };
}
