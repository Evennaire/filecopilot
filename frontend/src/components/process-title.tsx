import React, { useState } from 'react';
import {
  Card,
  CardContent,
  CardDescription,
  CardTitle,
} from "@/components/ui/card";
import o1 from "@/components/pics/1-on.png";
import f1 from "@/components/pics/1-finished.png";
import o2 from "@/components/pics/2-on.png";
import f2 from "@/components/pics/2-finished.png";
import o3 from "@/components/pics/3-on.png";
import f3 from "@/components/pics/3-finished.png";
import o4 from "@/components/pics/4-on.png";
import f4 from "@/components/pics/4-finished.png";

function ProcessTitle({ variant,show,result}) {
  const variants = {
    Variant1: { imageSrc: f1, title: "提炼关键词完毕。" },
    Variant2: { imageSrc: f2, title: "初步查询数据库完毕。" },
    Variant3: { imageSrc: f3, title: "进一步生成语句完毕。" },
    Variant4: { imageSrc: f4, title: "查询完毕。" },
    Variant5: { imageSrc: o1, title: "提炼关键词..." },
    Variant6: { imageSrc: o2, title: "初步查询数据库..." },
    Variant7: { imageSrc: o3, title: "准备进一步生成语句..." },
    Variant8: { imageSrc: o4, title: "进一步查询数据库..." },
  };

  const [showMoreInfo, setShowMoreInfo] = useState(false);
  const { imageSrc, title } = variants[variant];

  const toggleMoreInfo = () => {
    setShowMoreInfo(prevState => !prevState);
  };

  return (
    <Card className='process-visualization gap-3' style={{ display:show,width:"300px", marginTop: '10px', padding: '10px', border: '1px solid #CBD5E1', backgroundColor: '#FFFFFF', color: "#334155", boxShadow: '0 0 0 0' }}>
   
      <div className='process-title flex' style={{ alignItems: "center" }}>
        <img src={imageSrc} style={{ width: '30px', height: '30px' }} />
        <div style={{ margin: '10px' }}>
          <CardTitle style={{ fontSize: '20px', fontFamily: 'Inter, sans-serif' }}>
            {title}
          </CardTitle>
          <CardDescription onClick={toggleMoreInfo} style={{ cursor: 'pointer' }}>
            {showMoreInfo? ("Hide"):("Show More")}
          </CardDescription>
        </div>
      </div>
      
      {showMoreInfo && (
        <div className="more-info flex w-[160] justify-between px-4" style={{height:'50px',overflowY:"scroll",marginLeft:'30px',marginTop:'-10px'}}>
          {/* 缺接口：【过程可视化和展示部分2/2】
          这里的文字应该显示:
          1.返回的文件查询or解析过程，2.这一文件查询or解析过程返回的时间
          （之前的前端有查询功能的接口，前端可以自己试试移植一下） */}
          <div className="w-[50] text-sm text-muted-foreground" style={{ width: "80%" }}>
            {result}
          </div>
          {/* <p className="text-sm text-muted-foreground">13:21</p> */}
        </div>
      )}
      
    </Card>
  );
}

export default ProcessTitle;
