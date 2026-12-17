"""Run the actual classic formatter against fake sensor epochs on the host."""
from pathlib import Path
import tempfile, subprocess
source = (Path(__file__).resolve().parents[1]/'Firmware/v4.5_AiO_WEB/zHandlers.ino').read_text()
def function(signature):
    i = source.index(signature)
    return source[i:source.index('\n}', i)+2]+'\n'
code = r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include <string>
#include <cassert>
#define TM171_FRESH_MS 300
#define SENT_SLOTS 4
std::string output;
char lastSent[4][128], hprHeading[16]="90";
const char *fixTime="123456.00", *latitude="4807.038", *latNS="N", *longitude="01131.000", *lonEW="E",
 *fixQuality="4", *numSats="12", *HDOP="0.9", *altitude="100", *ageDGPS="0";
bool dual=true,implement=true,epochTmOk=true,epochDual=true,yawSignLocked=true,offsetSeeded=true,
 imuFrozen=false,dualF9pRollCurrent=true,dualF9pRefMiss=false,implementHprFieldsOk=true;
int classicSrc=1,blendLeft=0,epochHprQf=4,lastSentKind=0,ggaUtcCs=1;
char dualSrc='U';
float classicHdg=10, epochDualRoll=0,lastOut=90;
uint32_t ggaMs=990,hprMs=980,TM171lastData=5,nowMs=1000;
struct {int tm171YawSign;} cfg;
uint32_t millis(){return nowMs;}
bool receiverIsDual(){return dual;}
bool implementMode(){return implement;}
bool implementWorkClosed(){return true;}
void dtostrf(float n,int,int digits,char *out){sprintf(out,"%.*f",digits,n);}
void sendSentence(const char* body,int){output=body;}
''' + function('static bool implementNumber(') + function('static void sendClassic(') + r'''
void expect(const char* end){
 output.clear();
 sendClassic("10",0,0);
 assert(output.size()>=strlen(end) && output.substr(output.size()-strlen(end))==end);
}
int main(){
 assert(!implementNumber("",-45,45) && !implementNumber("nan",-45,45));
 expect(",W1,G10,A20,D1");
 classicSrc=2; expect(",D0"); classicSrc=1;
 blendLeft=1; expect(",D0"); blendLeft=0;
 epochHprQf=5; expect(",D0"); epochHprQf=4;
 implementHprFieldsOk=false; expect(",D0");
 dualSrc='F'; expect(",D1");
 dualF9pRollCurrent=false; expect(",D0"); dualF9pRollCurrent=true;
 dualF9pRefMiss=true; expect(",D0"); dualF9pRefMiss=false;
 epochTmOk=false; expect(",D1"); epochTmOk=true;
 dual=false; expect(",W1,G10,A5,I1");
 imuFrozen=true; expect(",I0"); imuFrozen=false;
 yawSignLocked=false; expect(",I0"); yawSignLocked=true;
 TM171lastData=300; expect(",I0"); TM171lastData=5;
 nowMs=1350; ggaMs=1340; expect(",G360,A5,I0");
 ggaUtcCs++; expect(",I1");
 implement=false; expect(",900,0,0,0");
 dual=true; expect(",90,0.00,0.00,0");
}
'''
with tempfile.TemporaryDirectory() as folder:
    exe = folder + '/test'
    subprocess.run(['g++','-std=c++17','-x','c++','-o',exe,'-'],input=code,text=True,check=True)
    subprocess.run([exe],check=True)
print('Implement health formatter tests passed')
