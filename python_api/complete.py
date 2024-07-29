from utils import *
from search2 import get_answer2
from python_api.complete_examples import *



def complete(database_name: str, input: str, include_src: bool = False):
    start_time = time.time()
    question_id = "tmp_id"
    completions = []
    for progress_update in get_answer2(input, database_name, question_id, history_window_size=1, completeMode=True):
        print("sent: " + str(progress_update))
        if progress_update['progress'] == 100:
            completions = progress_update['message']

    print("Complete Time Used]: ", time.time() - start_time, "s")
    completions_with_src = completions
    completions = [item['completion'] for item in completions if 'completion' in item]
    # 把每个??依次替换为completions里的内容，得到result
    # 把？?，?？，？？都替换为??
    result = input.replace("？?", "??").replace("?？", "??").replace("？？", "??")
    for completion in completions:
        result = result.replace("??", completion, 1)

    return {
        # "input": input,
        "completions": completions_with_src if include_src else completions,
        "result": result,
    }



if __name__ == "__main__":
    
    # complete(input1, "writing2")
    complete(input2, "meeting")
    # complete(input3, "novel")
    