#include <cassert>
#include <cstring>
#include <cstdio>
#include <TRMLLW7.hpp>
#include <AWDLDataFrame.hpp>
using namespace ItlAWDL;
int main(){
 unsigned cases=0;
 uint8_t eth[1514]={2,1,1,1,1,1,2,2,2,2,2,2,0x86,0xdd,0x60};
 uint8_t out[1600],ref[1600],copy[1514];
 for(unsigned n=40;n<=1500;n++){
  eth[18]=(n-40)>>8;eth[19]=(n-40)&255;
  for(unsigned i=54;i<14+n;i++)eth[i]=uint8_t(i+n);
  for(unsigned mode=0;mode<4;mode++){
   eth[0]=mode&2?0x33:2;
   size_t len=0,r=0,w=0;
   uint16_t seq=uint16_t(n*17);
   assert(buildPlainDataFrameFromEthernet(eth,n+14,eth+6,seq,ref,sizeof(ref),&r)==BuildResult::Ready);
   size_t target=r+(mode==1?2:0);
   memset(out,0xa5,sizeof(out));
   assert(trmBuildLLW(mode&1,eth,n+14,eth+6,seq,out,target-1,&len)==BuildResult::NoSpace);
   assert(!len);for(auto x:out)assert(x==0xa5);
   assert(trmBuildLLW(mode&1,eth,n+14,eth+6,seq,out,target,&len)==BuildResult::Ready);
   assert(len==target && out[len]==0xa5);
   assert(trmIsLLW7(out,len)==(mode==1));
   if(mode!=1)assert(!memcmp(out,ref,r));
   else assert(!memcmp(out+26,ref+24,r-24) && !memcmp(out+1,ref+1,23));
   DataFrameView v;
   assert(parseDataFrame(out,len,false,&v)==ParseResult::Valid && v.ip.lowLatency && v.wifiSequence==(seq&4095));
   assert(copyDataEthernet(v,copy,sizeof(copy),&w)==BuildResult::Ready && w==n+14 && !memcmp(eth,copy,w));
   ++cases;
  }
 }
 size_t z=0;
 assert(trmBuildLLW(true,nullptr,0,nullptr,0,out,0,&z)==BuildResult::Invalid);
 assert(!trmIsLLW7(nullptr,74));
 printf("LLW7 %u round trips OK\n",cases);
}
