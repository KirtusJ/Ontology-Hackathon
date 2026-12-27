#version 330
uniform mat3 camera;
uniform float seconds, scale, radius, side, reveal;
in vec3 P, d, loc;
out vec4 frag;
const vec3 ice=vec3(.03,.76,1.);
const vec3 white=vec3(.86,.99,1.);
const vec3 blue=vec3(.009,.26,.55);
const vec3 ink=vec3(.001,.012,.025);

float stripe(float z,float size){
    float v=abs(fract(z+.5)-.5);
    float dw=max(fwidth(z),.0001);
    return (1.-smoothstep(size-.57*dw,size+.57*dw,v))*min(1.,2.*size/dw)*(1.-smoothstep(.29,.65,dw));
}
void main(){
    float dist=length(P);
    if(dist>1.645) discard;
    vec3 drive=vec3(3.,4.,5.)*sin(loc);
    vec3 N=normalize(camera*drive);
    float g=clamp(abs(N.z),0.,1.);
    float rim=1.-g;
    vec3 n=(N.z<0.)?-N:N;
    vec3 L=normalize(vec3(-.6,.84,.4));
    float key=dot(n,L);
    float facing=clamp(.5+.5*key,0.,1.);
    vec3 mask=side*normalize(drive);
    // The banded light is engraved on angular coordinates and the normal map.
    vec3 spot=loc/scale;
    vec3 z=side*cos(loc);
    float lat=dot(mask,vec3(.31,.91,.27));
    float lon=atan(mask.z,mask.x)*.15915494;
    float wave=lat*2.9+1.3*dot(mask,vec3(1.,-.22,-.72))+
            .68*sin(4.*mask.x+1.5*mask.z)+.48*sin(3.*mask.y-3.*mask.x)+.5*dot(z,vec3(.65,.51,1.4));
    float rib=3.*wave+.25*sin(6.*lat+seconds*.23)+seconds*.036;
    float di=2.*sin(1.6*wave+.18*seconds)+2.4*mask.y+mask.x;
    float minor=stripe(rib*4.,.056);
    float major=stripe(rib,.028);
    float sparks=stripe(32.*lon+.21*sin(10.*lat),.065)*stripe(20.*mask.y,.073);
    float swath=pow(.5+.5*sin(3.3*wave+.24*seconds),4.);
    float glint=pow(facing,21.);
    float gloss=pow(max(dot(n,normalize(vec3(.78,-.45,.31))),0.),13.);
    float bright=pow(.5+.5*cos(4.*lon*6.283185+1.3*mask.y+seconds*.17),5.);
    float silhouette=pow(rim,3.);
    float strand=pow(max(0.,1.-abs(di+.41)),4.);
    vec3 col=ink;
    col+=blue*(.07+.53*swath)*(.1+facing*facing)*(.5+.9*rim);
    col+=ice*(.056*facing+.31*gloss+.22*glint+.095*strand);
    col+=mix(blue,ice,.25+.7*swath)*(minor*.26+major*.72)*(.22+.82*rim+.65*glint);
    col+=ice*(.08+.48*bright)*sparks;
    col+=white*(.38*glint+.52*gloss*major+.44*strand*minor);
    col+=ice*pow(rim,1.7)*(.45+.9*bright)+white*pow(rim,6.)*(.86+2.*bright);
    col+=white*pow(rim,12.)*.94;
    col+=ice*stripe(rib*.25,.005)*(.12+swath*.81);
    // Dim repeated copies, preserving the central connected chart.
    float fade=1.-smoothstep(.6,1.26,dist);
    float depth=.10+.90*smoothstep(-.33,.2,d.z);
    float ee=smoothstep(.0,.008,radius);
    col*=fade*fade*depth*(.83+.39*smoothstep(2.,4.8,radius));
    frag=vec4(col * (1.-.88*reveal),1.);
}
