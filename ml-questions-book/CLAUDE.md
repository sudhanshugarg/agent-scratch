# Machine Learning Questions Book 📚

## Project Status: In Planning

### Overview
Building a comprehensive, interactive HTML-based book that explores fundamental and advanced machine learning questions. The book will serve as both an educational resource and a reference guide for practitioners, organized into thematic chapters that build understanding progressively.

### Core Principles

1. **Progressive Complexity**: Start with foundational concepts, gradually increase depth
2. **Practical + Theoretical**: Balance mathematical rigor with real-world applications
3. **Interactive Learning**: Include examples, code snippets, visualizations where relevant
4. **Question-Driven**: Structure chapters around key questions practitioners ask
5. **Modular Design**: Each chapter should be independently readable but build on previous ones
6. **No Fluff**: Clear, concise explanations with actionable insights
7. **Living Document**: Continuously update with new insights and discoveries

### Intended Audience
- ML engineers and data scientists
- Students transitioning into ML
- Practitioners looking for deeper understanding
- Anyone building or deploying ML systems

## Chapter Structure (Planning)

### System Design & Architecture (Chapters 1-4)
1. **How Would You Design a ChatGPT Clone?** ✅ COMPLETE
   - Treating LLM as black box
   - Core components (API layer, memory, prompt engineering)
   - Architecture and design decisions
   - Common challenges and solutions

1b. **Adding Tool Calling & File Handling** ✅ COMPLETE
   - Tool/function calling architecture
   - Agentic loops (LLM decides which tools to use)
   - File upload and text extraction
   - Document chunking and indexing
   - Vector search and embeddings
   - RAG (Retrieval-Augmented Generation) pattern
   - Multi-step tool execution

2. **How Do You Build an Agent System?** (Next)
   - Multi-tool reasoning
   - Memory and state management
   - Complex multi-step task execution
   - Error handling and recovery

3. **How Do You Add RAG (Retrieval-Augmented Generation)?**
   - Vector databases and embeddings
   - Semantic search and chunking
   - Prompt augmentation with retrieved context
   - Evaluation strategies

4. **How Do You Fine-tune or Adapt a Model?**
   - When to fine-tune vs prompt engineer
   - Parameter-efficient fine-tuning (LoRA)
   - Domain adaptation strategies
   - Evaluation and iteration

### Architectural Questions (Chapters 5-8)
5. **When Should I Use Neural Networks?**
   - Different architectures and use cases
   - CNNs, RNNs, Transformers basics
   - How to choose

6. **What About Tree-Based Models?**
   - Decision trees, random forests, boosting
   - XGBoost, LightGBM overview
   - Strengths and weaknesses

7. **How Do I Handle Different Data Types?**
   - Tabular data strategies
   - Image and computer vision
   - Text and NLP fundamentals

8. **What Are Transformers and When to Use Them?**
   - Attention mechanism explained
   - Transformer architecture
   - LLMs and their applications

### Practical Questions (Chapters 9-12)
9. **How Do I Prepare Data Properly?**
   - Data cleaning and preprocessing
   - Feature engineering principles
   - Handling imbalanced data

10. **What About Hyperparameter Tuning?**
    - Grid search vs random search vs Bayesian
    - Learning rates, batch sizes, regularization
    - Early stopping and patience

11. **How Do I Deploy Models in Production?**
    - Model serving strategies
    - API design and scaling
    - Monitoring and debugging

12. **What About Ethics and Safety in ML?**
    - Bias in models and data
    - Interpretability and explainability
    - Responsible AI principles

### Advanced Questions (Chapters 13-15)
13. **How Do I Scale ML Systems?**
    - Distributed training
    - Model parallelism vs data parallelism
    - Resource optimization

14. **What's New in Current ML Research?**
    - Recent breakthroughs
    - Emerging techniques
    - Future directions

15. **How Do I Debug ML Systems?**
    - Common failure modes
    - Systematic debugging approaches
    - Tools and techniques

## Implementation Approach

### Phase 1: Planning & Structure ✅ COMPLETE
- [x] Create project folder
- [x] Define principles and structure
- [x] Finalize chapter list (shifted to system design + implementation focus)
- [x] Create first chapter

### Phase 2: Core Content
- [x] Write Chapter 1: How Would You Design a ChatGPT Clone?
- [x] Write Chapter 1b: Adding Tool Calling & File Handling
- [ ] Write Chapter 2: How Do You Build an Agent System?
- [ ] Write Chapter 3: How Do You Fine-tune or Adapt a Model?
- [ ] Write Chapters 4+: Continue with system design and implementation topics

### Phase 3: Initial HTML
- [ ] Create base HTML template with navigation
- [ ] Implement chapter structure
- [ ] Add styling (CSS for readability and navigation)
- [ ] Test navigation and readability

### Phase 4: Extended Content
- [ ] Complete remaining chapters 6-15
- [ ] Add code examples and visualizations
- [ ] Include interactive elements where useful

### Phase 5: Polish & Deployment
- [ ] Add table of contents with links
- [ ] Implement search functionality
- [ ] Test across browsers
- [ ] Prepare for website publishing

## File Structure

```
ml-questions-book/
├── CLAUDE.md                          # Project tracking & principles
├── README.md                          # Quick reference guide
├── chapters/
│   ├── 01-what-is-ml.md              # Chapter content in markdown
│   ├── 02-how-models-learn.md
│   ├── 03-good-models.md
│   └── ... (additional chapters)
├── assets/
│   ├── css/
│   │   └── style.css                 # Shared styling
│   ├── images/
│   │   └── (diagrams, illustrations)
│   └── js/
│       └── (interactive elements)
├── index.html                         # Final HTML book (auto-generated or hand-built)
└── build.py                           # Optional: script to convert markdown to HTML
```

## Key Success Criteria

- [ ] All 15 chapters written with clear explanations
- [ ] HTML renders beautifully on desktop and mobile
- [ ] Navigation between chapters is smooth and intuitive
- [ ] Code examples are tested and correct
- [ ] Content is accessible (good contrast, readable fonts, semantic HTML)
- [ ] Ready to publish to website

## Next Steps

1. **Prioritize chapters**: Which topics are most important to cover first?
2. **Create outlines**: Draft detailed outlines for first 5 chapters
3. **Write Chapter 1**: Start with foundational knowledge
4. **Build HTML template**: Create the basic structure for the book

## Notes & Discoveries

- (Will be updated as we learn and build)
