import {
    AlertDialog,
    AlertDialogAction,
    AlertDialogCancel,
    AlertDialogContent,
    AlertDialogDescription,
    AlertDialogFooter,
    AlertDialogHeader,
    AlertDialogTitle,
    AlertDialogTrigger,
  } from "@/components/ui/alert-dialog"
  import { Button } from "@/components/ui/button"
  import { TrashIcon } from "@radix-ui/react-icons"
  
  export function ClearDBAlert(handleClearDB) {
    return (
      <AlertDialog>
        <AlertDialogTrigger asChild>
        <Button variant="destructive" id="button_cleardb" style={{  width: '100%' }}>
                      <TrashIcon /> 清空数据库
                    </Button>
        </AlertDialogTrigger>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>你确定要清空数据库吗?</AlertDialogTitle>
            <AlertDialogDescription>
              该操作不能撤回，您之前上传的所有文件内容会被从数据库中永久性移除。
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>取消</AlertDialogCancel>
            <AlertDialogAction onClick={handleClearDB}>确定</AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    )
  }

  