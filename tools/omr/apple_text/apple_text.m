// Apple's own text reader (Vision), local. usage: vis OUT.json LANGS CORRECT(0/1) WORDS.txt|- MINH img...
#import <Foundation/Foundation.h>
#import <Vision/Vision.h>
#import <ImageIO/ImageIO.h>
int main(int n,const char**v){@autoreleasepool{
 if(n<6){VNRecognizeTextRequest*r=[VNRecognizeTextRequest new];r.recognitionLevel=VNRequestTextRecognitionLevelAccurate;NSLog(@"%@ rev %lu",[r supportedRecognitionLanguagesAndReturnError:nil],(unsigned long)r.revision);return 0;}
 NSArray*lang=[@(v[2]) componentsSeparatedByString:@","];BOOL corr=atoi(v[3]);NSArray*words=@[];
 if(strcmp(v[4],"-"))words=[[NSString stringWithContentsOfFile:@(v[4]) encoding:NSUTF8StringEncoding error:nil] componentsSeparatedByString:@"\n"];
 float mh=atof(v[5]);NSMutableDictionary*out=[NSMutableDictionary new];
 for(int i=6;i<n;i++)@autoreleasepool{NSString*p=@(v[i]);
  CGImageSourceRef s=CGImageSourceCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:p],nil);if(!s)continue;CGImageRef im=CGImageSourceCreateImageAtIndex(s,0,nil);double W=CGImageGetWidth(im),H=CGImageGetHeight(im);
  VNRecognizeTextRequest*r=[VNRecognizeTextRequest new];r.recognitionLevel=VNRequestTextRecognitionLevelAccurate;r.usesLanguageCorrection=corr;r.recognitionLanguages=lang;r.customWords=words;if(mh>0)r.minimumTextHeight=mh;
  NSDate*t=[NSDate date];NSError*e=nil;[[[VNImageRequestHandler alloc]initWithCGImage:im options:@{}]performRequests:@[r]error:&e];if(e)NSLog(@"%@",e);
  NSMutableArray*Ls=[NSMutableArray new];
  for(VNRecognizedTextObservation*o in r.results){NSArray*c=[o topCandidates:5];if(!c.count)continue;NSMutableArray*al=[NSMutableArray new],*ws=[NSMutableArray new];for(VNRecognizedText*x in c)[al addObject:@[x.string,@(x.confidence)]];
   VNRecognizedText*top=c[0];NSString*S=top.string;NSUInteger pos=0;
   for(NSString*tok in [S componentsSeparatedByString:@" "]){if(tok.length){NSRange g=NSMakeRange(pos,tok.length);VNRectangleObservation*b=[top boundingBoxForRange:g error:nil];if(b){CGRect q=b.boundingBox;[ws addObject:@{@"t":tok,@"b":@[@(q.origin.x*W),@((1-q.origin.y-q.size.height)*H),@((q.origin.x+q.size.width)*W),@((1-q.origin.y)*H)]}];}}pos+=tok.length+1;}
   CGRect q=o.boundingBox;[Ls addObject:@{@"alts":al,@"words":ws,@"b":@[@(q.origin.x*W),@((1-q.origin.y-q.size.height)*H),@((q.origin.x+q.size.width)*W),@((1-q.origin.y)*H)]}];}
  out[p]=@{@"sec":@(-[t timeIntervalSinceNow]),@"lines":Ls};CGImageRelease(im);CFRelease(s);}
 [[NSJSONSerialization dataWithJSONObject:out options:0 error:nil]writeToFile:@(v[1]) atomically:YES];}return 0;}
