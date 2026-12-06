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

Possibly. I would like to work as a structural engineer, but I do not yet have a clear understanding of how extensively OpenBIM is used in the industry. I believe these tools could be useful for structural modelling, analysis and collaboration, depending on the projects and workflows I work with in the future.

### Wrap up
Throughout A1–A5, I developed a better understanding of OpenBIM and how it can support infrastructure projects through better information exchange, coordination between engineering disciplines and integration with structural analysis tools. The course introduced me to different OpenBIM tools, including Blender, Bonsai, Python and IfcOpenShell, and helped me understand how information stored in IFC models can be extracted, checked and used for engineering purposes. Through the assignments, I gained practical experience in identifying design inconsistencies, defining use cases, developing automated checks and sharing results with others. I also learned how OpenBIM can reduce repetitive work and improve collaboration throughout the design process. Overall, the course provided a useful foundation for applying OpenBIM in my future work as a structural engineer, although I still need to develop my programming skills and understanding of its practical applications in industry. 

## 2. Individual Reflection – Student 2
- Learning Experience
- Developing the Tutorial and Tool
- Future Use of OpenBIM
- Individual Wrap-up


### Assignment Outcomes

This repository documents our OpenBIM work, from the A3 Jupyter tutorial to the A4 column-checking tool and our final A5 reflection.

- **[A3 – Jupyter Tutorial](../A3/tutorial_A3.ipynb):** We developed a tutorial using Python and IfcOpenShell to extract column information from an IFC model and perform simplified structural calculations.
- **[A4 – Column Checking Tool](../A4/README.md):** We developed the tutorial into a reusable Python tool to compare IFC column information with the structural report and perform illustrative axial utilization checks.
- **[A5 – Project Reflection](README.md):** We reflected on our learning experience, the development of the tutorial and tool, and the potential future applications of OpenBIM.
