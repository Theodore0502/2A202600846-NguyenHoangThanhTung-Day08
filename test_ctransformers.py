from ctransformers import AutoModelForCausalLM

print("Loading model...")
llm = AutoModelForCausalLM.from_pretrained("D:\\AI20K\\models\\Phi-3-mini-4k-instruct-q4.gguf", model_type="llama", gpu_layers=0)
print("Model loaded. Generating...")
response = llm("Hello, who are you?", max_new_tokens=20)
print(response)
