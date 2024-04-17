// @/elements/process-visualization.js

import * as React from "react";
import { useState } from "react";
import Box from '@mui/material/Box';
import Rating from '@mui/material/Rating';
import Typography from '@mui/material/Typography';

import { Textarea } from "@/components/ui/textarea"

import { CheckIcon } from "@radix-ui/react-icons"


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




function RatingComponent() {


    //用户输入数据
    const [value, setValue] = React.useState<number | null>(2);
    const [inputValue, setInputValue] = React.useState<string>('');
    const [cardVisible, setCardVisible] = useState(true);



    // submit事件
    
    const handleSubmit = () => {
        const userData = {
            rating: value,
            inputValue: inputValue,
            timestamp: new Date().toISOString()
        };

        const jsonData = JSON.stringify(userData);

        // 输出数据
        console.log(jsonData);
        setCardVisible(false);
    };





    return (
        <Card style={{ transition: '0.3s ease-in-out' }}>
            <div style={{ display: cardVisible ? 'block' : 'none' }}>
                <CardHeader style={{ marginLeft: '5px' }}>
                    How would you like to rate this result?
                </CardHeader>
                <CardContent style={{ marginTop: '0px' }}>
                    <Rating
                        /* style={{ marginLeft: '96px', marginBottom: '18px' }} */
                        name="simple-controlled"
                        value={value}
                        onChange={(event, newValue) => {
                            setValue(newValue);
                        }}
                        size="large"
                    />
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
