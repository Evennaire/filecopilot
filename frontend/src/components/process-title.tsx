import React, { useEffect, useState } from 'react';
import {
  Card,
  CardContent,
  CardDescription,
  CardTitle,
} from "@/components/ui/card";
import useDisplayManager from "@/components/display-manager"
import o1 from "@/components/pics/1-on.png";
import f1 from "@/components/pics/1-finished.png";
import o2 from "@/components/pics/2-on.png";
import f2 from "@/components/pics/2-finished.png";
import f2gif from "@/components/pics/2-finished.gif";
import o3 from "@/components/pics/3-on.png";
import f3 from "@/components/pics/3-finished.png";
import o4 from "@/components/pics/4-on.png";
import f4 from "@/components/pics/4-finished.png";
import psht from "@/components/pics/psht.png";

function ProcessTitle({ process_title, stage,variant,show,result, handleCollapsed}) {
  

  const variants = {
    Variant0: { imageSrc: psht, title: "处理中..." },
    Variant1: { imageSrc: f1, title: "提炼关键词完毕..." },
    Variant2: { imageSrc: f2gif, title: "初步查询数据库完毕..." },
    Variant3: { imageSrc: f3, title: "进一步生成语句完毕..." },
    Variant4: { imageSrc: f4, title: "查询完毕..." },
    Variant5: { imageSrc: o1, title: "提炼关键词..." },
    Variant6: { imageSrc: o2, title: "初步查询数据库..." },
    Variant7: { imageSrc: o3, title: "准备进一步生成语句..." },
    Variant8: { imageSrc: o4, title: "进一步查询数据库..." },
  };

  const { imageSrc, title } = variants[variant];

  const { getDisplayMode, checkCurrentDisplayMode } = useDisplayManager();
  let context_enabled = checkCurrentDisplayMode("calculationProcess", ['detailed']);

  const [showMoreInfo, setShowMoreInfo] = useState(context_enabled);
  useEffect(() => setShowMoreInfo(context_enabled), [context_enabled]);

  const toggleMoreInfo = () => {
    setShowMoreInfo(prevState => !prevState);
    handleCollapsed(process_title+"MoreINFO", !showMoreInfo, (!showMoreInfo)?3:2)
  };

  return (
    <Card className='process-visualization gap-3' style={{ 
    display: show,
    // marginTop: "10px",
    /* border: "1.8px solid #CBD5E1", */
    border: "0px solid #CBD5E1",
    /* borderRadius: "20px", */
    /* borderBottomRightRadius: message.role === "user" ? "0px" : "20px", */
    
    /* borderBottomLeftRadius: message.role === "assistant" ? "0px" : "20px", */
    backgroundColor: "rgba(0,0,0,0)",
    /* backgroundColor: '#ffffff', */
    boxShadow: "0 0 0 0",
    padding: "10px 0px",

    flexDirection: "row",
    alignItems: "center",
   /*  maxWidth: "75%", */
    width: "100%",
 }}>
      <div className='process-title flex gap-4 mt-2 mb-2' style={{ alignItems: "center" }}>
        <img src={imageSrc} className={variant==="Variant0" ? "w-2 h-2 m-2" : "w-6 h-6"} /* style={{ width: '30px', height: '30px' }} */ />
        <div style={{}}>
          <CardTitle className="font-light text-sm text-muted-foreground" style={{ fontSize: '14px' }}>
            {stage}
          </CardTitle>
          {/* { context_enabled && */}
            <CardDescription className="text-xs" onClick={toggleMoreInfo} style={{ cursor: 'pointer' }}>
              {showMoreInfo? ("Hide"):("Show More")}
            </CardDescription>
          {/* } */}
        </div>
      </div>
      
      {/* { context_enabled && showMoreInfo && ( */}
      { showMoreInfo && (
        <div className="more-info flex w-[160] justify-between px-4 light-scrollbar" style={{ maxHeight: '80px', overflowY: "auto", marginLeft: '30px' }}>
          <div className="w-[50] text-sm text-muted-foreground" style={{ width: "80%", whiteSpace: 'pre-wrap' }}>
            {result}
          </div>
          {/* <p className="text-sm text-muted-foreground">13:21</p> */}
        </div>
      )}
      
    </Card>
  );
}

export default ProcessTitle;

