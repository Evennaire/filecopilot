import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { ChevronDownIcon, ChevronRightIcon, ChevronUpIcon } from '@radix-ui/react-icons';
import {
  Card,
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

const CollapsibleProcessTitle = ({ stage, variant, show, result }) => {
  const [isCollapsed, setIsCollapsed] = useState(true);
  const [showMoreInfo, setShowMoreInfo] = useState(false);

  const toggleCollapse = () => {
    setIsCollapsed(!isCollapsed);
  };

  const variants = {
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
  // let step_enabled = checkCurrentDisplayMode("calculationProcess", ['basic', 'detailed']);

  const toggleMoreInfo = () => {
    setShowMoreInfo(prevState => !prevState);
  };

  return (
    <div className="gap-1" style={{marginBottom:'-20px'}}>
      <Button variant="ghost" size="sm" onClick={toggleCollapse} className="flex items-center ml-2 mt-2 p-2" style={{flexDirection: "row",
          alignItems: "center"}}>
        {isCollapsed ? <ChevronUpIcon className="w-4 h-4" /> : <ChevronDownIcon className="w-4 h-4" />}
        <p>历史记录</p>
       {/*  {isCollapsed ? '查看进度' : '隐藏进度'} */}
      </Button>
      {!isCollapsed && (
        <Card className='process-visualization gap-3' style={{
          display: show, 
          marginTop: '10px',
          border: "0px solid #CBD5E1",
          backgroundColor: "rgba(0,0,0,0)",
          boxShadow: "0 0 0 0",
          padding: "10px 20px",
          flexDirection: "row",
          alignItems: "center",
          width: "100%",
        }}>
          <div className='process-title flex gap-2' style={{ alignItems: "center" }}>
            <img src={psht} className="w-2 h-2 m-2" /* style={{ width: '10px', height: '10px' }} */ alt="Process Icon" />
            <div>
              <CardTitle className="font-light text-sm text-muted-foreground" style={{ fontSize: '14px' }}>
                {stage}...
              </CardTitle>
              { context_enabled &&
                <CardDescription className="text-xs" onClick={toggleMoreInfo} style={{ cursor: 'pointer' }}>
                  {showMoreInfo ? "Hide" : "Show More"}
                </CardDescription>
              }
            </div>
          </div>

          { context_enabled && showMoreInfo && (
            <div className="more-info flex w-[160] justify-between px-4" style={{ height: '50px', overflowY: "scroll", marginLeft: '30px', marginTop: '-10px' }}>
              <div className="w-[50] text-sm text-muted-foreground" style={{ width: "80%" }}>
                {result}
              </div>
            </div>
          )}
        </Card>
      )}
    </div>
  );
};

export default CollapsibleProcessTitle;

