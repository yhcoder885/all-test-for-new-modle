// 线性主缓冲保留灯丝强度，设备只支持 RGBA8 时沿用同一曝光。以实际渲染格式查询多采样能力。
const hdrEnabled=renderer.capabilities.isWebGL2&&!!contextGL.getExtension('EXT_color_buffer_float');
const colorBuffer=hdrEnabled?T.HalfFloatType:T.UnsignedByteType;
let availableMS=0;
if(renderer.capabilities.isWebGL2&&!touch&&!onCPU){
 let counts=contextGL.getInternalformatParameter(contextGL.RENDERBUFFER,hdrEnabled?contextGL.RGBA16F:contextGL.RGBA8,contextGL.SAMPLES);
 availableMS=Array.from(counts||[]).find(n=>n<=4)||0;
}
