# Selected O*NET features for draft BLS analysis

These variables are **task and work-characteristic measures**, not 
validated AI-exposure scores. Any model correlation is descriptive until 
exposure construction and causal interpretation are supported.

## Selected manageable feature list

| Feature | Conceptual group | Scale | Theoretical relevance |
|---|---|---|---|
| `onet_essential_skills__2_a_1_a_reading_comprehension__lv` | Cognitive abilities | Level | Reading-comprehension demands are relevant to language-based AI because text understanding can assist or reshape document-intensive work. |
| `onet_essential_skills__2_a_1_c_writing__lv` | Cognitive abilities | Level | Writing requirements are relevant to generative-language tools that may complement or substitute for communication-heavy tasks. |
| `onet_essential_skills__2_a_2_a_critical_thinking__lv` | Cognitive abilities | Level | Critical-thinking requirements capture reasoning and judgment, which may reduce or modify AI exposure rather than measure exposure directly. |
| `onet_essential_skills__2_a_2_b_active_learning__lv` | Cognitive abilities | Level | Active learning reflects the ability to acquire new knowledge and adapt as tools and tasks change. |
| `onet_essential_skills__2_a_1_e_mathematics__lv` | Cognitive abilities | Level | Mathematical reasoning is relevant to analytical work and may indicate complementarity with quantitative AI tools. |
| `onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv` | Computer and information-processing activities | Level | Data-analysis activity is directly relevant to AI-assisted pattern recognition, summarization, and decision support. |
| `onet_work_activities__4_a_3_b_1_working_with_computers__lv` | Computer and information-processing activities | Level | Direct computer use may indicate digital task exposure and the potential for software or AI tools to augment or automate work. |
| `onet_work_activities__4_a_2_b_1_making_decisions_and_solving_problems__lv` | Problem solving | Level | Complex problem-solving captures judgment and adaptation that may complement or constrain automated systems. |

## Categories not directly represented

- **Routine or repetitive activities** — Not directly represented: The supplied skills, knowledge, and work-activity files do not provide a standalone routine/repetitive construct.
- **Technology skills** — Not directly represented: The supplied O*NET Technology Skills file was not included; computer/electronics knowledge and computer work activity are used only as adjacent measures.
- **Education and experience** — Not directly represented: The supplied O*NET data does not include a source education/experience table in this project snapshot.

## Use in draft analysis

- Use the eight selected level variables for parsimonious EDA.
- Keep O*NET as a static occupation characteristic, not a repeated time-varying predictor.
- Do not label any individual score or category mean as an 'AI exposure score'.
- A future composite could be considered only after defining items, scaling, 
weighting, sensitivity analysis, and external validation.
