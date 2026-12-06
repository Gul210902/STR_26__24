# A5: Reflection
## Group 24 – Structural Analysis

### Overview of Our Work
Our group focused on structural analysis in the Advanced BIM course (41934), using OpenBIM methods to connect structural engineering information with an IFC building model. Our main objective was to investigate how column information could be extracted, analysed and checked against the structural report for DTU Building 308.

### Group Reflection and Feedback
**Did the tool address the identified use case?**

Yes, our `column_check` tool addressed the identified use case by extracting column information from the IFC model and comparing column dimensions and lengths with the structural report. It helped identify inconsistencies and provided illustrative axial utilization calculations. We also connected our tool to the collaborative workflow through the Speckle tool diagram and shared our results in a JSON file for use by our structural engineering group. The other group considered the tool useful, although we did not receive structured feedback.

**At which stage of Advanced Building Design can the tool be used?**

Our tool is mainly applicable in **Stage C (Outline Design)**, where structural systems are developed and coordinated with other disciplines. It can help identify differences between the IFC model and structural report, allowing the design team to review column information before proceeding to detailed design in Stage D.

### 1. Individual Reflection – Gulshan Kumar (s252589)

### Tutorial Development Process

**Did the process of the course enable you to answer or define questions that you might need later for tutorial?**

Yes, the course helped us identify and answer questions while developing our A3 Jupyter tutorial. We learned how to extract structural information from IFC models using Python and IfcOpenShell, connect it with structural report data, and perform simplified column calculations. The process also helped us understand the importance of checking model information and recognising the limitations of our assumptions, which guided the development of our A4 tool.

**Would you have preferred less choice in selecting use cases?**

No, I think the flexibility in choosing use cases was appropriate. It allowed us to select a topic related to our interest in structural engineering and develop our own approach.

**Was the number of tools used in the course appropriate?**

I think the number of tools was appropriate. We used almost all of them during our tutorial and tool development, as well as for collaboration with other groups. Each tool helped us understand different aspects of OpenBIM, so I would prefer to keep them all.


#### Learning Experience

At the beginning of the course, I had some experience with BIM modelling but limited knowledge of OpenBIM and IFC-based analysis. Through the assignments, I developed a better understanding of how building information can be extracted, analysed, shared and coordinated in project.

I would now place myself at the **Self Learner level, with demonstrated skills at the Analyst level**. In A3, I learned to extract and analyse IFC information using Python and IfcOpenShell. In A4, I applied this knowledge to develop a reusable column-checking tool, learning independently how to organise Python functions, automate structural checks, test our code and interpret the results. This process strengthened my ability to explore unfamiliar tools, solve programming problems and apply new methods, which reflects my progression towards the Self Learner level.

I also explored collaborative information exchange using Speckle and function diagrams to understand how different analyses can be connected and their results shared. This helped me recognise the difference between traditional file-based workflows and more integrated approaches.

Although I have gained practical experience with OpenBIM analysis, I still need to develop our knowledge of advanced IFC data structures, API-based information exchange and the integration of BIM models with structural analysis software.

In the future, I want to work as a structural engineer, and I believe OpenBIM will help me connect BIM models with structural analysis software, automate design checks and reduce manual modelling work. It could also improve collaboration with architects and other disciplines by making information exchange more efficient and reliable.


#### Future Use of OpenBIM

I am not yet sure whether I will use OpenBIM tools in my thesis, as I have not finalised my research topic. I would like to focus on the seismic design of buildings, but I still need to explore whether OpenBIM will be relevant.

I would like to work as a structural engineer, and I believe OpenBIM will play an important role in my professional career. The knowledge gained from this course could help me with structural modelling, analysis, automated design checks and collaboration with other engineering disciplines, depending on the projects and workflows I work with in the future.

### Wrap up: my journey through A1–A5
Throughout A1–A5, I developed a better understanding of OpenBIM and how it can support infrastructure projects through better information exchange, coordination between engineering disciplines and integration with structural analysis tools. The course introduced me to different OpenBIM tools, including Blender, Bonsai, Python and IfcOpenShell, and helped me understand how information stored in IFC models can be extracted, checked and used for engineering purposes. Through the assignments, I gained practical experience in identifying design inconsistencies, defining use cases, developing automated checks and sharing results with others. I also learned how OpenBIM can reduce repetitive work and improve collaboration throughout the design process. Overall, the course provided a useful foundation for applying OpenBIM in my future work as a structural engineer.

### 2. Individual Reflection – Aida Amirbabaei (s216201)

### Tutorial Development Process

**Did the course help me answer or define questions for my thesis?**
Partly. I am in my first semester and my specialisation is structures, so I have not chosen my thesis topic yet. But the course made me ask how reliable the information is when a model and a report are made by different people, and how this can be checked automatically. This is a question I could take with me into a structural thesis.

**Would I have preferred less choice in the use cases?**
Yes. I would have preferred fewer choices. As a beginner, it took time to understand the options before I could start, and a shorter list would have helped me focus on the analysis sooner.

**Was the number of tools OK?**
For me there were many tools at the same time: Python, IfcOpenShell, the terminal, GitHub, IDS, BPMN, Miro and node-comply. The hardest one for me was Python. I had written code before, but only in MATLAB, so Python and its way of working with packages and files were new to me. I had not even used the command line (cmd) before this course; I learned it here for the first time.


### Learning Experience

**My level at the beginning and at the end.**
When we started, I had never written Python; my only coding experience was in MATLAB. In our A2 README I rated my confidence in Python as 0 (Strongly Disagree). Looking at the Analyst rubric, I started below Level 1: I knew BIM models from Revit, but I had never looked at the IFC data behind them.

I would place myself at the end between **Level 2 and Level 3**. I can run our standalone IfcOpenShell tool (`A4/column_check`), change the settings, run the tests and the IDS check, and read the result file. I understand what each function does (CAPT, CONN, CALC, CHEK, COMM) and how the data moves from the IFC model to `result.json`. I could not yet write a tool like this from an empty file on my own.

The most important things I learned:
- **IFC is data, not only geometry.** A column has a name, a type with a profile, a quantity set (the area and length of the column) and a storey. Our tool uses these to check a report.
- **A model and a report can disagree.** Our claim check found that 4 of the 27 column types in Table 6 (S103, S113, S114, S203) have a different size in the model. Before this course I would have trusted both documents.
- **An IDS can find gaps in a model.** Our IDS showed that two S204 columns have no length in the model. A tool should report missing information instead of turning it into a zero.
- **Real data and assumptions must be kept apart.** Some loads and material values were not in the report we had, so we marked them clearly as DEMO values. The model-vs-report check uses only real data.
- **Working together on GitHub.** I learned to work in a shared repository, upload files, commit, and use a permalink to point to one exact version of a result. I also drew our tool as connected function blocks in node-comply, linked to our code and result.

**What else do I still need to learn?**
I need to write Python myself, not only run and read it. I also need the structural part: a real Eurocode column check with buckling and bending, using the loads from the full report instead of assumed values.

**How might I use OpenBIM in the future?**
For checking that a model agrees with calculations and reports before hand-in, and for writing IDS requirements so that a model contains the information an engineer needs.

### Future Use of OpenBIM

**Am I likely to use OpenBIM tools in my thesis?**
Maybe. I have not chosen my topic yet, but I find these tools very attractive. Once you learn them, using them feels like solving an engineering exercise, and when you solve it, it becomes really interesting.

**Am I likely to use OpenBIM tools in my professional life in the next 10 years?**
Yes. Model checking and data requirements (IDS) will become normal in engineering projects, and I now understand what happens behind these checks.

### Wrap up: my journey through A1–A5

In **A1** we looked at a model forensically and found that it does not always agree with what is claimed about it. In **A2** we chose our claim: the existing columns of Building 308 can carry the new floors, and we described the use case in BPMN. In **A3** we made a tutorial that reads the columns and calculates a simple axial utilization. In **A4** we turned it into a tool built on the course starter, compared the model with Table 6 of the structural report, added an IDS and tests, and presented it. In **A5** I see that the biggest change for me is not only learning Python. It is that I now look at a BIM model as information that can be checked, and I ask where each number comes from.


### Assignment Outcomes

This repository documents our OpenBIM work, from the A3 Jupyter tutorial to the A4 column-checking tool and our final A5 reflection.

- **[A3 – Jupyter Tutorial](../A3/tutorial_A3.ipynb):** We developed a tutorial using Python and IfcOpenShell to extract column information from an IFC model and perform simplified structural calculations.
- **[A4 – Column Checking Tool](../A4/README.md):** We developed the tutorial into a reusable Python tool to compare IFC column information with the structural report and perform illustrative axial utilization checks.
- **[A5 – Project Reflection](README.md):** We reflected on our learning experience, the development of the tutorial and tool, and the potential future applications of OpenBIM.
