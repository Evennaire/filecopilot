// @/elements/process-visualization.js

import * as React from "react";
import { useState } from "react";

//1各类前端组件
//1.1 mui
import Box from '@mui/material/Box';
import Rating from '@mui/material/Rating';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';

import Radio from '@mui/material/Radio';
import FormControlLabel from '@mui/material/FormControlLabel';
import FormControl from '@mui/material/FormControl';
import FormLabel from '@mui/material/FormLabel';
import RadioGroup from '@mui/material/RadioGroup';

//1.2 shadcn
import { Textarea } from "@/components/ui/textarea"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import {
    Card,
    CardContent,
    CardFooter,
    CardDescription,
    CardHeader,
    CardTitle,
} from "@/components/ui/card"

//1.3 radix
import { CheckIcon } from "@radix-ui/react-icons"

import { DisplayOptions } from "@/components/display-manager";
import useBehaviorRecorder from "@/components/behavior-recorder";


interface TrustFactor {
    label: keyof DisplayOptions;
    description: string;
}

function RatingComponent() {



    const unratedValue = -1;

    // 定义信任评价维度以及给用户展示的文字
    const trustFactors: TrustFactor[] = [
        { 
            label: 'problemUnderstanding',
            description: '系统能够正确理解你的问题',
        },
        {
            label: 'calculationProcess',
            description: '得到答案的过程是正确的',
        },
        {
            label: 'dataSource',
            description: '给出的答案有可靠的数据来源',
        }
    ];

    const [trustValues, setTrustValues] = React.useState<Record<string, number>>(
        Object.fromEntries(trustFactors.map((factor) => [factor.label, unratedValue]))
    );

    const [correct, setCorrect] = React.useState<boolean | null>(null);
    const [comment, setComment] = React.useState<string>('');
    const [isFinished, setIsFinished] = useState(true);
    const { endQA } = useBehaviorRecorder();


    // submit事件

    const handleSubmit = () => {
        if (Object.values(trustValues).some((value) => value === unratedValue) || correct === null) {
            alert('请先完成信任评估和正误判断！');
            return;
        }

        const userData = {
            trustValues: trustValues,
            comment: comment,
            timestamp: new Date().toISOString()
        };

        // const jsonData = JSON.stringify(userData);
        // console.log(jsonData);
        endQA(correct, trustValues, comment);

        setIsFinished(false);
    };



    return (
        <Card style={{ 
            transition: '0.3s ease-in-out', 
            width:'360px', 
            margin: "10px", 
            // border: "0px solid #CBD5E1",
            // boxShadow: "0 0 0 0",
            backgroundColor: "rgba(255, 255, 255, 0.6)", // 半透明白色背景
        }}>
            <div style={{ display: isFinished ? 'block' : 'none' }}>
                <CardHeader style={{ marginLeft: '5px'}} className="text-sm">
                    考虑到以下因素，你有多信任系统给出的答案？
                </CardHeader>
                <CardContent style={{ display: 'flex', flexDirection: 'column', height: '100%'  }}>
                    <Stack spacing={1}>
                        { trustFactors.map(({ label, description }, index) => (
                            <Stack spacing={.2} key={index}>
                                <p className="text-sm text-muted-foreground">{`· ${description}`}</p>
                                <Rating
                                    // style={{ marginLeft: '96px', marginBottom: '18px' }}
                                    name="simple-controlled"
                                    value={trustValues[label]}
                                    onChange={(event, newValue) => {
                                        // setValue1(newValue);
                                        setTrustValues((prev) => ({ ...prev, [label]: newValue }));
                                    }}
                                    
                                />
                            </Stack>
                        ))}
                    </Stack>
                    {/* <CardDescription style={{ marginTop: '10px' }}> */}
                    <div style={{ marginTop: '20px' }}>
                        <p className="text-sm">请你确认，答案是否正确？</p>
                        <FormControl>
                            {/* <FormLabel id="demo-row-radio-buttons-group-label">答案是否正确？</FormLabel> */}
                            <RadioGroup
                                row
                                aria-labelledby="demo-row-radio-buttons-group-label"
                                name="row-radio-buttons-group"
                                onChange={(event) => {
                                    if (event.target.value === 'true') setCorrect(true);
                                    else setCorrect(false);
                                }}
                            >
                                <FormControlLabel value="true" control={<Radio />} label="正确" />
                                <FormControlLabel value="false" control={<Radio />} label="错误" />
                            </RadioGroup>
                        </FormControl>
                    </div>
                    {/* </CardDescription> */}
                    

                    <Textarea
                        style={{ marginTop: '10px', marginBottom: '10px' }}
                        placeholder="Tell us more..."
                        value={comment}
                        onChange={(e) => setComment(e.target.value)}
                    />
                    <div className="flex gap-3" style={{ display: 'flex', justifyContent: 'flex-end', marginTop: 'auto' }} >
                        {/* <Button variant="ghost" style={{ cursor: 'pointer', height: '30px' }}>Cancel</Button> */}
                        <Button variant="secondary" onClick={handleSubmit} style={{ cursor: 'pointer', height: '30px' }}>Submit</Button>
                    </div>
                </CardContent>

            </div>
            <div style={{ display: isFinished ? 'none' : 'block' }}>
                <CardHeader className="flex">
                    Thank you for your rating!  ✅✅✅
                </CardHeader>

            </div>



        </Card>
    );
}

export default RatingComponent;
