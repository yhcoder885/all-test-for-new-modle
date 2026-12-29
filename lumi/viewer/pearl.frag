#version 300 es
precision highp float;
precision highp int;
in vec3 pastel;
in vec3 printed;
in float pen;
uniform sampler2D paint;
uniform int pass;
out vec4 outputColor;
vec3 toDisplay(vec3 c){
 return mix(12.92*c,1.055*pow(max(c,vec3(0.)),vec3(.41666667))-.055,step(.0031308,c));
}
void main(){
 if(pass==1&&pen<.001)discard;
 vec3 c=pastel;
 if(printed.z>.0001)c=mix(c,texture(paint,printed.xy).rgb,printed.z);
 outputColor=vec4(toDisplay(c),pass==2?.62:1.);
}
