
#schema
#CUDA_VISIBLE_DEVICES=6 llamafactory-cli train examples/train_lora/FinGQL/schema/qwen2.5_14B_instruct_lora_sft.yaml
#CUDA_VISIBLE_DEVICES=6 llamafactory-cli train examples/train_lora/FinGQL/schema/qwen2.5_14B_instruct_lora_predict.yaml
#CUDA_VISIBLE_DEVICES=7 llamafactory-cli train examples/train_lora/FinGQL/schema/llama3.2_3B_instruct_lora_sft.yaml
CUDA_VISIBLE_DEVICES=7 llamafactory-cli train examples/train_lora/FinGQL/schema/llama3.2_3B_instruct_lora_predict.yaml
#
##schema_chinese
#CUDA_VISIBLE_DEVICES=6 llamafactory-cli train examples/train_lora/FinGQL/schema_chinese/qwen2.5_14B_instruct_lora_sft.yaml
#CUDA_VISIBLE_DEVICES=6 llamafactory-cli train examples/train_lora/FinGQL/schema_chinese/qwen2.5_14B_instruct_lora_predict.yaml
CUDA_VISIBLE_DEVICES=7 llamafactory-cli train examples/train_lora/FinGQL/schema_chinese/llama3.2_3B_instruct_lora_sft.yaml
CUDA_VISIBLE_DEVICES=7 llamafactory-cli train examples/train_lora/FinGQL/schema_chinese/llama3.2_3B_instruct_lora_predict.yaml

#schema_relative
#CUDA_VISIBLE_DEVICES=6 llamafactory-cli train examples/train_lora/FinGQL/schema_relative/qwen2.5_14B_instruct_lora_sft.yaml
#CUDA_VISIBLE_DEVICES=6 llamafactory-cli train examples/train_lora/FinGQL/schema_relative/qwen2.5_14B_instruct_lora_predict.yaml

#schema_relative_chinese
#CUDA_VISIBLE_DEVICES=6 llamafactory-cli train examples/train_lora/FinGQL/schema_relative_chinese/qwen2.5_14B_instruct_lora_sft.yaml
#CUDA_VISIBLE_DEVICES=6 llamafactory-cli train examples/train_lora/FinGQL/schema_relative_chinese/qwen2.5_14B_instruct_lora_predict.yaml

