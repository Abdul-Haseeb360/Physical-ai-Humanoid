# Research Findings: Physical AI Textbook — Module 4: Vision-Language-Action (VLA)

## Decisions

- **Decision**: Book Framework: Docusaurus
  - **Rationale**: Chosen for its superior developer experience, automatic sidebar generation, and rich features suitable for technical documentation. It provides a robust and maintainable platform for a textbook with extensive code examples and diagrams.
  - **Alternatives Considered**: MkDocs, GitBook. Both were evaluated but Docusaurus was selected for its flexibility and community support for complex documentation sites.

## Research Approach

- **Workflow**: Research-concurrent. This involves integrating research directly into the writing process for each section, rather than completing all research upfront. This ensures that content is up-to-date and directly informs the practical examples.
- **Primary Sources**: Official documentation for key technologies including ROS 2, Gazebo/Fortress, and Isaac Sim. These provide the most accurate and current technical information.
- **Secondary Sources**: Academic papers from NVIDIA, relevant robotics textbooks, and specialized Vision-Language-Action (VLA) research papers. These sources will provide theoretical foundations, advanced concepts, and cutting-edge developments.
- **Content Recording**: All content will adhere to APA citation style. Each section will explicitly reference its source, include relevant quotes or explanations, document verified results, and provide reproducible code examples.

## Testing Strategy

- **Docusaurus Build Validation**:
  - The Docusaurus build pipeline (`npm run build`) must execute cleanly without errors.
  - Sidebar navigation will be verified to ensure the correct module hierarchy and links.
  - All internal links and anchors will be checked for broken references.
- **Content Quality Assurance**:
  - All factual claims and technical assertions must be supported by APA citations.
  - All provided code examples must be fully runnable and verifiable in a Docker/Ubuntu environment.
  - All diagrams (e.g., Mermaid) must be reproducible from their markdown source.
- **Acceptance Criteria**: Each module is expected to fulfill its respective `/sp.specify` requirements. The Capstone project's humanoid demo must be fully functional within the simulated environment.