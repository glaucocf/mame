/* Conta paletas e usos por quadro a partir de dados já registrados. */
#include <stdint.h>
#include <string.h>
typedef uint8_t U;
typedef uint32_t W;
static U sprite[2048][256], chars[2048][64], upper[512][1024];
static U active[2048],prom[2560],map[65536], fg[2048];
static W occupied[65536],seq;
static unsigned short rect[16][512][33][33];
/* Para cada canto do tile, máscara das posições de cor do retângulo
   recortado. A janela é maior que o tile nos dois eixos. */
static uint16_t used[768][4][33][33];
static uint16_t opaque[16];

static int pixel(const U *r,int base,int half,int size,int x,int y){
    int b=base+(x/8)*size*2+y*2+(x%8)/4,sh=3-(x%4);
    int a=r[b]>>sh,z=half?(r[b+half]>>sh):0;
    return ((a>>4)&1)+((a&1)<<1)+((z>>4&1)<<2)+((z&1)<<3);
}
__declspec(dllexport) void prepare(const U *ch,const U *up,const U *sp,const U *mp,const U *pr,const U *lo){
    memcpy(prom,pr,2560);memcpy(map,mp,65536);
    memset(active,0,sizeof active);memset(fg,0,sizeof fg);
    for(int id=0;id<2048;id++){
        for(int i=0;i<256;i++)active[id]|=(sprite[id][i]=pixel(sp,id*64,131072,16,i%16,i/16));
        for(int i=0;i<64;i++)fg[id]|=(chars[id][i]=pixel(ch,id*16,0,8,i%8,i/8));
    }
    for(int id=0;id<512;id++)for(int i=0;i<1024;i++)
        upper[id][i]=pixel(up,id*256,131072,32,i%32,i/32);
    for(int id=0;id<768;id++)for(int corner=0;corner<4;corner++){
        uint16_t (*t)[33]=used[id][corner];
        for(int y=1;y<=32;y++)for(int x=1;x<=32;x++){
            int u=(corner&1)?32-x:x-1,v=(corner&2)?32-y:y-1;
            int pen=id<512?upper[id][v*32+u]:pixel(lo,(id&127)*256,32768,32,u,v);
            t[y][x]=t[y-1][x]|t[y][x-1]|(1u<<pen);
        }
    }
    for(int p=0;p<16;p++){
        opaque[p]=0;
        for(int c=0;c<16;c++){
            int j=p*16+c;
            if((prom[0x400+j]&15)!=15 || (prom[0x500+j]&3)!=0)opaque[p]|=1u<<c;
        }
    }
    for(int p=0;p<16;p++)for(int id=0;id<512;id++){
        unsigned short (*r)[33]=rect[p][id];
        for(int y=1;y<=32;y++)for(int x=1;x<=32;x++){
            int j=p*16+upper[id][(y-1)*32+x-1];
            int op=(prom[0x400+j]&15)!=15 || (prom[0x500+j]&3)!=0;
            r[y][x]=r[y-1][x]+r[y][x-1]-r[y-1][x-1]+op;
        }
    }
}
static int opa(int x,int y){
    int k=((x&65535)>>5)*16+((y&255)>>5)*2, a=map[k+1];
    int id=map[k]+((a&1)<<8),p=(a>>2)&15;
    int h=(x&31)^((a&64)?31:0),v=(y&31)^((a&128)?31:0);
    int j=p*16+upper[id][v*32+h];
    return (prom[0x400+j]&15)!=15 || (prom[0x500+j]&3)!=0;
}
static W plane(int plane,int sx,int sy){
    W mask=0;
    for(int x=-(sx&31);x<256;x+=32)for(int y=16-((sy+16)&31);y<240;y+=32){
        int k=plane*32768+(((x+sx)&65535)>>5)*16+(((y+sy)&255)>>5)*2;
        int a=map[k+1],p=(a>>2)&15;
        if(mask&(1u<<p))continue;
        if(!plane){
            int l=x<0?-x:0,h=x>224?256-x:32,t=y<16?16-y:0,b=y>208?240-y:32;
            if(a&64){int j=l;l=32-h;h=32-j;}
            if(a&128){int j=t;t=32-b;b=32-j;}
            unsigned short (*r)[33]=rect[p][map[k]+((a&1)<<8)];
            if(r[b][h]-r[b][l]-r[t][h]+r[t][l]==0)continue;
        }
        mask|=1u<<p;
    }
    return mask;
}
static void pens(int lower,int sx,int sy,uint16_t *result){
    for(int x=-(sx&31);x<256;x+=32)for(int y=16-((sy+16)&31);y<240;y+=32){
        int k=lower*32768+(((x+sx)&65535)>>5)*16+(((y+sy)&255)>>5)*2;
        int a=map[k+1],p=(a>>2)&15;
        int id=map[k]+(lower?512:((a&1)<<8));
        int w=x<0?32+x:x>224?256-x:32, h=y<16?16+y:y>208?240-y:32;
        int corner=(a>>6)^(x<0?1:0)^(y<16?2:0);
        result[p]|=used[id][corner][h][w];
    }
}
/* r começa em D000, d em F000. Coordenadas antes da rotação da tela. */
__declspec(dllexport) void frame(const U *r,const U *d,int layer,int ctrl,W *out,W *stats,uint16_t *bg){
    int sx=r[2048]+256*r[2049],sy=r[2050],lx=r[2051]+256*r[2052];
    W mask=0,raw=0,cm=0;
    seq++;
    if(ctrl&128)for(int t=64;t<960;t++){
        int a=r[1024+t];
        if(fg[r[t]+((a&224)<<3)])cm|=1u<<(a&31);
    }
    out[2]=(layer&16)?plane(0,sx,sy):0;
    out[3]=(layer&32)?plane(1,lx,0):0;
    memset(bg,0,64);
    if(layer&16)pens(0,sx,sy,bg);
    if(layer&32)pens(1,lx,0,bg+16);
    W up=0,lo=0;
    for(int i=0;i<16;i++){
        if(bg[i]&opaque[i])up|=1u<<i;
        if(bg[16+i])lo|=1u<<i;
    }
    out[5]=(up!=out[2] || lo!=out[3]);
    out[4]=cm;
    if(layer&64)for(int i=0;i<4096;i+=32){
        int a=d[i+1],id=d[i]+((a&224)<<3),p=a&15;
        int x=d[i+3]-((a&16)<<4),y=d[i+2];
        if(x<=-16 || y==0 || y>=240 || !active[id])continue;
        int l=x<0?-x:0,h=x>240?256-x:16,t=y<16?16-y:0,b=y>224?240-y:16;
        W colors=0;
        for(int v=t;v<b;v++)for(int u=l;u<h;u++){
            int pen=sprite[id][16*v+u];
            if(!pen)continue;
            raw|=1u<<p;
            int xx=x+u,yy=y+v,j=yy*256+xx;
            if(occupied[j]==seq)continue;
            occupied[j]=seq;
            if((layer&16)&&(prom[0x900+16*p+pen]&8)&&opa(sx+xx,sy+yy))continue;
            if(ctrl&128){
                int z=(yy>>3)*32+(xx>>3);
                if(chars[r[z]+((r[z+1024]&224)<<3)][(yy&7)*8+(xx&7)])continue;
            }
            colors|=1u<<pen;
        }
        if(colors){
            mask|=1u<<p;
            stats[p*2048+id]++;
            stats[32768+p]|=colors;
        }
    }
    out[0]=mask;out[1]=raw;
}
