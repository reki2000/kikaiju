import * as T from 'three';

// トーンマッピング済みの映像をGPU内で合成する。字幕はDOMで別に描画。
export function compositor(renderer){
 const scene=new T.Scene(),camera=new T.Camera(),size=new T.Vector2();
 const uniforms={
   before:{value:null},after:{value:null},blend:{value:1},
   wet:{value:new T.Vector2()},clock:{value:0},pixel:{value:new T.Vector2()}
 };
 const mat=new T.ShaderMaterial({
   uniforms,depthTest:false,depthWrite:false,toneMapped:false,
   vertexShader:`varying vec2 st;
     void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`,
   fragmentShader:`varying vec2 st;
     uniform sampler2D before,after;
     uniform float blend,clock;
     uniform vec2 wet,pixel;
     vec3 viewColor(sampler2D tex,float submerged){
       if(submerged<.5)return texture2D(tex,st).rgb;
       vec2 p=(st-.5)*vec2(pixel.y/pixel.x,1.);
       float t=clock;
       vec2 flow=vec2(sin(22.*p.y+t*1.6+sin(p.x*8.-t))+.38*sin(p.y*49.-t*2.),
                      cos(p.x*17.-t*1.2+p.y*6.)+.36*sin(p.x*33.+t));
       vec2 uv=st+flow*vec2(pixel.x/pixel.y,1.)*.0026;
       float edge=smoothstep(.12,.76,length(p));
       vec2 d=pixel*(.85+edge*1.65);
       vec3 c=texture2D(tex,uv).rgb*.36;
       c+=.16*(texture2D(tex,uv+d).rgb+texture2D(tex,uv-d).rgb+
                texture2D(tex,uv+vec2(d.x,-d.y)).rgb+texture2D(tex,uv+vec2(-d.x,d.y)).rgb);
       float shaft=pow(.5+.5*sin(p.x*17.+p.y*5.+sin(p.x*13.+t*.56)+t*.43),5.);
       return mix(c,vec3(.09,.41,.48),.055+edge*.11)+vec3(.032,.086,.092)*shaft*st.y;
     }
     void main(){
       vec3 c=viewColor(after,wet.y);
       if(blend<1.)c=mix(viewColor(before,wet.x),c,blend);
       gl_FragColor=vec4(c,1.);
     }`
 });
 const plane=new T.Mesh(new T.PlaneGeometry(2,2),mat);plane.frustumCulled=false;scene.add(plane);
 function copy(slot){
   renderer.getDrawingBufferSize(size);
   let tex=slot.value;
   if(!tex||tex.image.width!==size.x||tex.image.height!==size.y){
     tex?.dispose();tex=slot.value=new T.FramebufferTexture(size.x,size.y);
     tex.minFilter=tex.magFilter=T.LinearFilter;
   }
   renderer.copyFramebufferToTexture(tex);
 }
 return {
   previous(){copy(uniforms.before)},
   draw(blend,oldSea,sea,time){
     if(blend===1&&!sea)return;
     copy(uniforms.after);
     uniforms.pixel.value.set(1/size.x,1/size.y);
     uniforms.clock.value=time;uniforms.blend.value=blend;
     uniforms.wet.value.set(+oldSea,+sea);
     renderer.render(scene,camera);
   }
 };
}
