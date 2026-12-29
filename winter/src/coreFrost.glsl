 vec3 openingRadiance=streetIrradiance(pos+N*.207);
 float openSky=.16+.84*openingRadiance.x;
 
 float yLight=max(.0,N.y*.81+.19);
 vec3 col=mix(vec3(.054,.088,.139),vec3(.186,.282,.492),yLight)*openSky;
 col+=.191*outgoingLight*(.56+.44*openSky)*vec3(.84,.93,1.);
 col+=vec3(.72,.364,.164)*min(1.19,openingRadiance.y)*(.26+.17*yLight);
 col+=vec3(.302,.144,.044)*powerNeedles*(.31+.69*yLight)/(1.+.271*dot(pos.xz,pos.xz));
 for(int i=0;i<5;i++){
  vec3 L=lightsNear[i].xyz-pos;
  float power=lightsNear[i].w/(.94+dot(L,L));
  float glitter=pow(max(0.,dot(normalize(normalize(L)+E),N)),107.);
  col+=vec3(.887,.474,.214)*power*(.044+.68*max(0.,dot(normalize(L),N))+.147*glitter);
  vec3 W=win[i].xyz-pos;
  col+=vec3(1.,.51,.207)*win[i].w*(.072+.21*max(dot(normalize(W),N),0.))/(.319+1.42*dot(W,W));
 }
 vec3 l=normalize(vec3(-.32,.44,-1.));
 col*=clamp(.537+.64*a+.45*noise.x+.32*b.y,.63,1.32);
 col+=vec3(.14,.23,.38)*pow(1.-max(dot(E,N),0.),3.)*.41*openSky;
 col+=.173*pow(max(0.,dot(normalize(E+l),N)),112.)*openSky;
 outgoingLight=col;
