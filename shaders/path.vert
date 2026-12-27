#version 330
in vec3 point;
uniform mat3 camera;
uniform float scale, reveal;
out float glow;
void main(){
    // At the start s decreases along the strip. In the antipodal chart it increases.
    int i=gl_VertexID/2;
    float h=float(i)/64.;
    float lane=2.*float(gl_VertexID%2)-1.;
    vec3 p=2.*atan(tan(point*scale*.5)*exp(-h*(.5+2.2*reveal)))/scale;
    vec3 d=camera*p;
    vec2 t=normalize((camera*sin(p*scale)).xy);
    vec2 pos=d.xy+vec2(-t.y,t.x)*lane*.00113;
    gl_Position=vec4(pos.x*.5625,pos.y,-d.z*.5,1.);
    float bright=fract(.177*float(gl_InstanceID));
    glow=(.16+.56*bright*bright)*(1.-smoothstep(.0,1.,h))*(.17+.83*smoothstep(-.28,.31,d.z))*reveal;
}
