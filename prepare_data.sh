#schema
#CUDA_VISIBLE_DEVICES=7 python data_prepare.py \
#    --schema_path ./data/schema.json  \
#    --input_file  ./data/final_data/train.json  \
#    --prompt_key Query \
#    --target_key GQL \
#    --prompt_type schema \
#    --save_name FinGQL_train_schema \
#
#CUDA_VISIBLE_DEVICES=7 python data_prepare.py \
#    --schema_path ./data/schema.json  \
#    --input_file  ./data/final_data/test.json  \
#    --prompt_key Query \
#    --target_key GQL \
#    --prompt_type schema \
#    --save_name FinGQL_test_schema \
#
##schema_chinese
#CUDA_VISIBLE_DEVICES=7 python data_prepare.py \
#    --schema_path ./data/schema.json  \
#    --input_file  ./data/final_data/train.json  \
#    --prompt_key Query \
#    --target_key GQL \
#    --prompt_type schema_chinese\
#    --save_name FinGQL_train_schema_chinese
#
#CUDA_VISIBLE_DEVICES=7 python data_prepare.py \
#    --schema_path ./data/schema.json  \
#    --input_file  ./data/final_data/test.json  \
#    --prompt_key Query \
#    --target_key GQL \
#    --prompt_type schema_chinese\
#    --save_name FinGQL_test_schema_chinese

#schema_relative
#CUDA_VISIBLE_DEVICES=7 python data_prepare.py \
#    --schema_path ./data/schema.json  \
#    --input_file  ./data/final_data/train.json  \
#    --prompt_key Query \
#    --target_key GQL \
#    --prompt_type schema_relative \
#    --save_name FinGQL_train_schema_relative \

CUDA_VISIBLE_DEVICES=7 python data_prepare.py \
    --schema_path ./data/schema.json  \
    --input_file  ./data/final_data/test.json  \
    --prompt_key Query \
    --target_key GQL \
    --prompt_type schema_relative \
    --save_name FinGQL_test_schema_relative \

#schema_relative_chinese
#CUDA_VISIBLE_DEVICES=7 python data_prepare.py \
#    --schema_path ./data/schema.json  \
#    --input_file  ./data/final_data/train.json  \
#    --prompt_key Query \
#    --target_key GQL \
#    --prompt_type schema_relative_chinese \
#    --save_name FinGQL_train_schema_relative_chinese \

CUDA_VISIBLE_DEVICES=7 python data_prepare.py \
    --schema_path ./data/schema.json  \
    --input_file  ./data/final_data/test.json  \
    --prompt_key Query \
    --target_key GQL \
    --prompt_type schema_relative_chinese \
    --save_name FinGQL_test_schema_relative_chinese \

#CUDA_VISIBLE_DEVICES=7 llamafactory-cli train examples/train_lora/qwen2.5_14B_instruct_lora_sft.yaml
#CUDA_VISIBLE_DEVICES=7 llamafactory-cli train examples/train_lora/qwen2.5_14B_instruct_lora_predict.yaml
#llamafactory-cli chat examples/inference/llama3_lora_sft.yaml
#llamafactory-cli export examples/merge_lora/llama3_lora_sft.yaml