# Verfeinerung von Schleifeninvarianten mit adaptivem Feedback, Codevergleich und Caching: Integration von LLMs und Verifizierern

## Refining Loop Invariants with Adaptive Feedback, Code Comparison & Caching: Integrating LLMs and Verifiers

Welcome to the **LLM-Driven Invariant Generation and Verification Framework**! This repository explores the intersection of formal verification and machine learning, leveraging the power of **Large Language Models (LLMs)** to automate and enhance the process of generating and validating loop invariants. Whether you're a researcher, engineer, or student, this framework offers tools and insights to push the boundaries of software verification.

In this research, we present a novel framework **FramaLLM**. 
It is an advanced loop invariant generation framework that combines 
Large Language Models with formal verification tools to automate 
software verification. The system integrates LLM-based invariant 
generation with Frama-C verification, featuring AST-enhanced prompt
engineering, similarity-based caching for invariant reuse, and 
structured feedback loops for optimized loop invariant generation. 
Our tool provides multiple operational modes (Base, AST-enhanced, and Cache-enabled) to optimize verification success across diverse program types and complexity levels.

Below you can refer to the architecture diagram of FramaLLM and setup details. The framework has been packaged as a combination of muliple Docker containers orchestrated by docker-compose for ease of setup and use for end-users.

### FramaLLM- Architecture Diagram
![image info](architecture/architecture-diagram.jpg)

## Quick Start Guide

### Prerequisites

Before you begin, ensure you have the following installed on your system:

- **Docker** (version 20.10 or later)
- **Docker Compose** (version 2.0 or later)
- **Git** for cloning the repository

### Installation & Setup

1. **Clone the Repository**
   ```bash
   git clone https://collaborating.tuhh.de/cim9186/FramaLLM.git
   cd FramaLLM
   ```

2. **Configure Environment Variables**
   
   Create a `.env` file in the root directory with the following configuration:
   ```bash
   # LLM Configuration
   USE_OPEN_ROUTER=True
   MODEL=openai/gpt-3.5-turbo  # or your preferred LLM model
   LLM_KEY=your_openrouter_api_key_here
   ```
   
   **How to obtain your LLM_KEY:**
   - Visit [OpenRouter.ai](https://openrouter.ai/)
   - Create an account and purchase credits
   - Generate an API key from your dashboard
   - Replace `your_openrouter_api_key_here` with your actual API key

3. **Build and Start the Framework**
   ```bash
   # Build and start all services
   docker-compose up
   
   # Check if containers are running
   docker-compose ps
   ```

4. **Access the Framework**
   ```bash
   # Enter the main application container
   docker-compose exec framallm bash
   
   # You're now inside the container and can run the framework commands
   ```

### Usage Examples

Once inside the container, you can:

```bash
./framallm.sh --path-to-program --mode 

Below modes are supported:
--verbose or -v (optional)
--ast or -a (optional)
--cache or -c (optional)

You can specify the mode you want to execute in the bash cmd above. 
The shell file internally calls the main entry point of our solution- CodeAnalysis.py 
```


### Project Structure

```
├── docker-compose.yml         # Multi-service container orchestration
├── Dockerfile                 # Main application container definition
├── .env                       # Environment configuration (create this file)
├── sv-benchmarks/             # Original SV-COMP benchmark files
├── sv-benchmarks-cleaned/     # Pre-processed benchmark files
├── src/                       # Source code directory
└── README.md                  # This file
```

### Research Impact

This framework has been evaluated on **35 candidate programs** across 7 SV-COMP categories, refer to the report's Chapter 5 for detailed evaluation results and analysis.

### Citation

If you use this framework in your research, please cite:

```bibtex
@misc{llm-invariant-framework,
  title={Refining Loop Invariants with Adaptive Feedback, Code Comparison \& Caching: Integrating LLMs and Verifiers},
  author={[Milan Bhardwaj]},
  year={2025},
  url={[https://collaborating.tuhh.de/cim9186/FramaLLM.git]}
}
```

### Support

For questions, issues, or contributions:
- Open an issue on GitLab
- Contact the maintainers

---