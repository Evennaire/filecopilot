// @/elements/process-visualization.js

import * as React from "react";
import { useState } from "react";

//1各类前端组件
//1.1 mui
import Box from '@mui/material/Box';
import Rating from '@mui/material/Rating';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';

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





function RatingComponent() {


    //用户输入数据
    const [value1, setValue1] = React.useState<number | null>(2);
    const [value2, setValue2] = React.useState<number | null>(4);

    const [inputValue, setInputValue] = React.useState<string>('');
    const [cardVisible, setCardVisible] = useState(true);



    // submit事件

    const handleSubmit = () => {
        const userData = {
            rating1: value1,
            rating2: value2,
            inputValue: inputValue,
            timestamp: new Date().toISOString()
        };

        const jsonData = JSON.stringify(userData);

        // 输出数据
        console.log(jsonData);
        setCardVisible(false);
    };





    return (
        <Card style={{ transition: '0.3s ease-in-out', width:'280px'}}>
            <div style={{ display: cardVisible ? 'block' : 'none' }}>
                <CardHeader style={{ marginLeft: '5px',fontSize:'14px'}}>
                    How would you like to rate our app?
                </CardHeader>
                <CardContent style={{ marginTop: '0px' }}>
                <Stack spacing={1}>

                    <Stack spacing={.2}>
                    <p className="text-sm text-muted-foreground">· 生成结果是否好?</p>
                        <Rating
                            /* style={{ marginLeft: '96px', marginBottom: '18px' }} */
                            name="simple-controlled"
                            value={value1}
                            onChange={(event, newValue) => {
                                setValue1(newValue);
                            }}
                            
                        />
                        </Stack>
                    <Stack spacing={.2}>
                    <p className="text-sm text-muted-foreground">· 软件是否方便？</p>
                        <Rating
                            /* style={{ marginLeft: '96px', marginBottom: '18px' }} */
                            name="simple-controlled"
                            value={value2}
                            onChange={(event, newValue) => {
                                setValue2(newValue);
                            }}
                           
                        />
                        </Stack>
                        </Stack>
                    



                    <Textarea
                        style={{ marginTop: '10px', marginBottom: '10px' }}
                        placeholder="Tell us more..."
                        value={inputValue}
                        onChange={(e) => setInputValue(e.target.value)}
                    />
                    <div className="flex gap-3" style={{ position: "relative", float: "right", /* marginTop: "6px",  */marginBottom: "20px" }} >
                        {/* <Button variant="ghost" style={{ cursor: 'pointer', height: '30px' }}>Cancel</Button> */}
                        <Button variant="secondary" onClick={handleSubmit} style={{ cursor: 'pointer', height: '30px' }}>Submit</Button>
                    </div>
                </CardContent>

            </div>
            <div style={{ display: cardVisible ? 'none' : 'block' }}>
                <CardHeader className="flex">
                    Thank you for your rating!  ✅✅✅
                </CardHeader>

            </div>





        </Card>
    );
}

export default RatingComponent;
