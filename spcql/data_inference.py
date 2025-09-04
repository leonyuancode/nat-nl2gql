from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer
from utils import *

# device = torch.device(6)
device = "cuda"
model_name_or_path = "/home/LLMs/Qwen/Qwen2.5-14B-Instruct/"
weight_path = "./saves/qwen2.5-14b-Instruct-sql/lora/sft/checkpoint-500/"
# 加载原始 LLM
tokenizer = AutoTokenizer.from_pretrained(model_name_or_path)
model = AutoModelForCausalLM.from_pretrained(model_name_or_path, torch_dtype="auto",
                                             device_map="auto")
# 给原始 LLM 安装上你的 LoRA tool
# model = PeftModel.from_pretrained(model, weight_path).half().to(device)
model = PeftModel.from_pretrained(model, weight_path)


def model_output(test_text):
    inputs = tokenizer(test_text, return_tensors="pt").to(device)
    pred = model.generate(**inputs, max_new_tokens=4096, repetition_penalty=1.1)
    res = (tokenizer.decode(pred.cpu()[0], skip_special_tokens=True))
    print(res)
    res = res.replace(test_text, "").replace("[gMASK]sop  ", "")
    return res


for data in read_json_data("./data/test_schema_relative_chinese.json")[:3]:
    prompt = data["instruction"]
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": prompt}
    ]
    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )
    model_inputs = tokenizer([text], return_tensors="pt").to(device)

    generated_ids = model.generate(
        **model_inputs,
        max_new_tokens=2000
    )
    generated_ids = [
        output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
    ]

    response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
    print(response)

# CUDA_VISIBLE_DEVICES=7
