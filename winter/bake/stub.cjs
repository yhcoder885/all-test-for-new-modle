"use strict";
const window=globalThis;
class Path2D{}
const fs=require("node:fs"),THREE={};
Function("exports","module","!"+fs.readFileSync("THREE_PATH","utf8"))(THREE,{exports:THREE});
const headlessCanvas=()=>({width:0,height:0,getContext(){
 let brush=new Proxy({canvas:this,measureText:t=>({width:10*t.length}),
    createImageData:(w,h)=>({width:w,height:h,data:new Uint8ClampedArray(4*w*h)}),
    getImageData:(a,b,w,h)=>({width:w,height:h,data:new Uint8ClampedArray(4*w*h)})},
  {get(v,k){return v[k]===undefined?()=>brush:v[k]}});
 return brush;
}});
const document={body:{prepend(){}},createElement:headlessCanvas,createElementNS:headlessCanvas};
const innerWidth=1440,innerHeight=900,devicePixelRatio=1;
const noop=()=>{};
THREE.WebGLRenderer=function(){return{domElement:{},capabilities:{isWebGL2:true,maxTextureSize:16384},shadowMap:{},
 getContext(){return{getExtension:()=>null}},getMaxAnisotropy:()=>8}};
THREE.TextureLoader.prototype.load=function(){return new THREE.Texture()};
