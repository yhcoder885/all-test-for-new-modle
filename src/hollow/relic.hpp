#pragma once
#include "basin.hpp"
inline V baseOf(float x,float z){return V{x,macroBase(x,z),z};}
void rubble(V p,V u,V v,V w,float chip,float tint,int seed,int mat=STONE){
    Rng r(seed);
    V axis[6]={u,v,w,-u,-v,-w};
    for(int k=0;k<6;k++){
        V n=axis[k],a=axis[(k+1)%3],b=axis[(k+2)%3];
        int start=world.verts.size();
        int nx=max(3,(int)(8*length(a))),ny=max(3,(int)(8*length(b)));
        for(int j=0;j<=ny;j++)for(int i=0;i<=nx;i++){
            float x=2.f*i/nx-1,z=2.f*j/ny-1;
            V q=p+n+a*x+b*z;
            float wear=fb3(q*4.f,3);
            float c=smooth(.82f,1.f,max(fabsf(x),fabsf(z)));
            world.v(q+unit(n)*(wear*chip-.006f*c),V(),1-.16f*c,tint*(1+wear*.13f));
        }
        world.joinGrid(start,nx,ny,mat);
    }
}
void gateway(float x,float z){
    V center=baseOf(x,z)-Y*.18f;
    V u=unit(V(.94f,-.04f,.32f));
    V h=unit(V(.04f,1,.018f));
    V v=unit(cross(u,h));
    Rng rng(954);
    // A low, partially buried, battered opening. Stones are laid in real courses.
    for(int edge:{-1,1}){
        V p=center+u*(1.25f*edge);
        for(int i=-3;i<=5;i++){
            float y=.425f*i;
            float w=.35f+.23f*(i<1)+.14f*(i==5);
            rubble(p+h*y+v*rng(-.02f,.02f),u*w,h*.207f,v*(w+.12f),.045f,rng(.7f,1.15f),i*3+edge+124);
            if(i==4)rubble(p+h*(y+.081f),u*(w+.065f),h*.025f,v*(w+.15f),.009f,.64f,i+edge+54);
        }
        for(int j=1;j<=5;j++){
            V q=p+u*(edge*j*.81f);
            int height=(int)rng(.01f,2.87f);
            if(edge==1&&j<3)height=3;
            if(edge==-1&&j>3)break;
            for(int i=-3;i<height;i++)rubble(q+h*(i*.373f),u*.405f,h*.185f,v*rng(.31f,.40f),.055f,rng(.48f,.96f),j*13+i*25+82);
        }
    }
    rubble(center+h*2.604f,u*1.85f,h*.26f,v*.63f,.071f,.99f,203);
    rubble(center+h*2.92f,u*1.99f,h*.065f,v*.70f,.032f,.84f,174);
    // A warped open leaf, individual recessed planks with broken lower edges.
    V hinge=center-u*.87f-v*.12f;
    V doorU=unit(u*.44f-v*.9f);
    for(int i=0;i<11;i++){
        float rise=rng(1.95f,2.22f);
        rubble(hinge+doorU*(i*.107f)+h*((rise-.44f)*.5f),doorU*.052f,h*((rise+.44f)*.5f),u*.051f,.015f,rng(.68f,1.08f),561+i,TIMBER);
    }
    for(float y:{.54f,1.69f})rubble(hinge+doorU*.49f+h*y+u*.07f,doorU*.59f,h*.055f,u*.035f,.01f,.69f,95,BRONZE);
    for(int i=0;i<38;i++){
        float u0=rng(-5,5),v0=rng(-3,3);
        if(fabsf(u0)<1.7f&&v0<0)continue;
        float a=rng(-1,1),s=rng(.061f,.4f);
        V p=baseOf(x+u0,z+v0);
        rubble(p,rotate(X,Y,a)*s,rotate(Y,X,a*.4f)*(s*.6f),rotate(Z,Y,a)*(s*.56f),s*.22f,rng(.54f,1.04f),i*53+2);
    }
}
void cypress(float x,float z,float height,float radius,int seed,V lean){
    V root=baseOf(x,z)-Y*.54f;
    Rng rng(seed);
    float phase=rng(0,tau);
    int sections=17;
    auto trunk=[&](float t){return root+lean*(t*t)+Y*(height*t)+X*(.057f*sinf(t*9+phase))+Z*(.068f*sinf(13*t+.24f*phase));};
    for(int i=0;i<sections;i++){
        float f=(float)i/sections,g=(float)(i+1)/sections;
        world.stick(trunk(f),trunk(g),radius*(.175f-.156f*f),radius*(.175f-.156f*g),7,TWIG,rng(.61f,.92f));
    }
    int branches=(int)(height*27);
    for(int i=0;i<branches;i++){
        float t=rng(.045f,.99f),phase=i*2.399963f;
        V a=trunk(t),dir=X*cosf(phase)+Z*sinf(phase);
        float fat=powf(sinf((t-.03f)*3.21f),.41f)*(.58f+.93f*(1-t));
        float spread=radius*fat*rng(.51f,1.02f);
        V end=a+dir*spread+Y*(min(height*(1-t),spread*rng(.44f,1.81f)))-X*spread*(.17f+.08f*sinf(t*21));
        world.stick(a,end,radius*.022f,.006f,4,TWIG,rng(.42f,.67f));
        for(int tuft=0;tuft<8;tuft++){
            V anchor=mix(a,end,rng(.17f,1));
            V off=cross(Y,dir)*rng(-.51f,.51f)*spread;
            float size=rng(.31f,.58f)*spread+.039f;
            V tip=anchor+off+Y*size+dir*(.25f*size);
            float tint=rng(.41f,.98f);
            for(int m=0;m<6;m++){
                V b=mix(anchor,tip,rng(.11f,.95f));
                V leaf=unit(V(rng.pm(),rng(.55f,2.2f),rng.pm()));
                V r=onPlane(leaf)*rng(.053f,.149f)*size;
                V e=b+leaf*rng(.17f,.45f)*size;
                int k=world.verts.size();
                world.v(anchor,V(),.6f,tint);
                world.v(e+r,V(),1,tint);
                world.v(e+Y*(.19f*size),V(),1,tint);
                world.v(e-r,V(),1,tint);
                world.quad(k,k+1,k+2,k+3,CYPRESS);
            }
        }
    }
}
void shrine(){
    float x=shrineXZ.x,z=shrineXZ.z;
    gateway(x-1,z);
    cypress(x+2.7f,z+.7f,8.4f,1.03f,4821,{-.82f,0,.07f});
    cypress(x+4.4f,z+1.6f,6.9f,.78f,423,{-.27f,0,.16f});
    cypress(x+.92f,z+2.5f,7.15f,.95f,887,{-.36f,0,.21f});
    cypress(x-4.36f,z+.61f,5.42f,.72f,348,{-.53f,0,.31f});
    cypress(x-4.26f,z+2.18f,6.72f,.83f,4354,{-.33f,0,.19f});
    cypress(x+1.27f,z+1.13f,4.53f,.54f,321,{-.62f,0,.18f});
}
void scrub(){
    // Seeded clumps of dried sedge, each fibre rooted to the actual dune.
    Rng r(34839);
    for(int i=0;i<1230;i++){
        float x,z;
        if(shot==0){x=r(-1.45f,1.45f); z=r(-3.4f,.4f);if(fabsf(x-footX(z))<.26f||r()>.004f)continue;}
        else{
            if(i<680){x=shrineXZ.x+r(-7,7);z=shrineXZ.z+r(-3.f,2.2f);}
            else if(shot==4){x=12+r(-6,6);z=20+r(-4,4);}
            else {x=r(-9,8);z=r(-6,2);}
            if(fabsf(x-footX(z))<.52f||fb(x*.78f,z*.78f+52,3)<.23f)continue;
        }
        float height=shot==0?.085f:r(.095f,.49f);
        for(int j=0;j<r(16,51);j++){
            float a=r(0,tau);
            V d=V(cosf(a),0,sinf(a));
            float b=r(.008f,.71f);
            float h=height*r(.48f,1.34f);
            V root=V(x,0,z)+d*(b*h*.43f);
            float ao;
            root.y=terrain(root.x,root.z,ao)-.021f;
            V bend=d*(b*1.04f)-X*r(.24f,.69f);
            float curl=r(.12f,.67f),sag=r(.23f,.88f);
            float width=(shot==0?.00133f:.00166f)*r(.52f,1.61f);
            float tint=r(.56f,1.36f);
            int k=world.verts.size(),parts=shot==0?12:5;
            for(int m=0;m<=parts;m++){
                float u=float(m)/parts;
                V p=root+(Y*(u-sag*b*u*u*u)+bend*(u*(.3f+.84f*u))+cross(Y,d)*(curl*u*u*.31f))*h;
                V w=unit(cross(Y,d)+X*(.58f*sinf(4*u+2*a)))*width*(1.03f-u*u);
                world.v(p-w,V(),.62f+.38f*u,tint);world.v(p+w,V(),.62f+.38f*u,tint);
                if(m)world.quad(k-2,k-1,k+1,k,SEDGE);
                k+=2;
            }
        }
    }
}
void buildWorld(){
    world.verts.reserve(2600000);world.tris.reserve(4500000);
    ground();
    if(shot!=0){vault();stones();shrine();}
    scrub();world.commit();
}

