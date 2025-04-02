[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.15127206.svg)](https://doi.org/10.5281/zenodo.15127206)


# Guradian LLM System : 

A modular **AI usage safety and orchestration layer between users and target LLMs** . It filters prompts using rule-based validation, enforces rate limits, logs activity, performs semantic search, and routes safe queries to the LLM. It consists of:

- A **Policies Referee Plugin** for rule-based prompt validation
- A **Guardian Kernel API** that coordinates validation, caching, semantic search, logging, and model inference
- Integration with **LLaMA 3.1**, **Redis**, **MongoDB**, and **ChromaDB**

---

## 🚦 Purpose

To act as a **pluggable safety and coordination layer** in a larger multi-agent or LLM-based application.

This system ensures:
- Unsafe prompts are filtered early
- Valid prompts are enriched and forwarded to an LLM
- Prompt-response pairs are cached, logged, and embedded for future semantic search

## 🧩 Architecture Overview



![Architecture Diagram](Architecture.png)

## 🧠  Features

- Rule-based prompt validation via validators.py
- Local semantic search via ChromaDB
- Real-time LLaMA inference via Ollama
- Prompt-response logging in MongoDB
- Chat history caching in Redis
- Rate limiting per user


## Policies_Referee

Policies_Referee is a plug-in that uses static, manually crafted rules and patterns to act as a pre-display filter between user inputs and a large language model (LLM). The system analyzes the input prompts, checking for benign or malicious patterns. If the input is determined to be safe, it will be enriched with a set of pre-defined templates containing reminder rules before being passed to the LLM. The LLM then classifies the input into two categories: 0 for safe and 1 for malicious.
His features are:
- Input validation using predefined static rules and pattern matching.
- Enrichment of safe prompts with reminder templates.
- Classification of inputs as safe (0) or malicious (1) using a fine-tuned LLM model.
- Designed to work seamlessly with any LLM that can be integrated with plug-ins. For this stage, it was only tested with the model llama3.1.

### Plugin Testing Dataset
This repository contains a custom dataset created to evaluate the plugin's performance in differentiating between benign and malicious prompts.
This dataset is saved under https://www.kaggle.com/datasets/chaimajaziri/malicious-and-benign-dataset


## 📄 License

This project is licensed under the [MIT License](LICENSE).  
© 2025 Chaima Jaziri


## Get Started
Follow these steps to get the application up and running:

```bash
git clone https://github.com/Chaima-Ja/Policies_Referee.git
pip install -r requirements.txt
python src/app.py
