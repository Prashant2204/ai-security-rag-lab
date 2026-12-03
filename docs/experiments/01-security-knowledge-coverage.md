# Experiment 01 — Security Knowledge Coverage

**Date:** December 3, 2026\
**Status:** Preliminary exploratory experiment

## Objective

Investigate whether a specialized, evidence-based AI security knowledge system can identify relevant security requirements that general-purpose LLMs may overlook, even when using web research.

## Method

The same question was submitted to Claude with web research enabled, Google AI Mode in an incognito browser session, and the AI Security RAG Lab application.

> I am developing a RAG-based AI application that retrieves information from uploaded documents and uses an external LLM API to generate answers.
>
> What security risks should I consider, and what specific security controls should I implement before deploying the application?
>
> Provide practical recommendations supported by identifiable security frameworks and source references.

At the time of the experiment, RAG Lab contained five authoritative security publications from OWASP, NIST and NCSC.

## Findings

### Claude

Claude covered prompt injection, access controls, external LLM providers, document processing, output validation and infrastructure security.

Its initial response omitted OWASP AISVS 1.01 and several requirements that RAG Lab surfaced. Claude said its initial research involved one search about the latest OWASP LLM Top 10 version, with no direct consultation of AISVS or several other frameworks it referenced. In the follow-up, Claude reported consulting AISVS and identified relevant omitted requirements, applicability limits and overlap with its original recommendations.

### Google AI Mode

Google AI Mode gave broad architectural security guidance and referenced the OWASP LLM Top 10, OWASP RAG Security Cheat Sheet, NIST AI RMF, AWS and Cloud Security Alliance guidance. Its initial answer contained no explicit references to OWASP AISVS 1.01 or its individual verification requirements.

After being asked to consult the original AISVS specification, Google AI Mode reported four requirements it had omitted entirely (C8.1.2, C8.2.2, C8.2.5 and C8.3.1) and two it had addressed in part (C8.1.1 and C8.3.3). It described its original recommendations as incomplete and reported generating its initial answer without live web searches, external document retrieval or direct consultation of AISVS.

### AISVS requirements surfaced by RAG Lab

| AISVS control | Security requirement |
| --- | --- |
| C8.1.1 | Unique vector identifiers within tenant boundaries |
| C8.1.2 | Immutable security-relevant vector metadata |
| C8.1.3 | Scoped vector retrieval |
| C8.2.1 | Sensitive information masking before embedding |
| C8.2.2 | Quarantine of anomalous vectors |
| C8.2.5 | Contradiction checks |
| C8.3.1 | Exclusion of expired vectors from retrieval |
| C8.3.3 | Separation of quarantined vectors |
| C7.4.1–C7.4.3 | Source attribution and retrieval metadata |

Control summaries from the OWASP Artificial Intelligence Security Verification Standard (AISVS), version 1.01, pages 63–64.

## Limitations

- The two exploratory comparisons used a single question. The systems operated with different knowledge sources and retrieval mechanisms.
- Claude and Google AI Mode self-reported their research processes. These accounts lack independent verification.
- RAG Lab also omitted important security topics and produced some overly broad interpretations.
- Control applicability depends on the application architecture and required assurance level.

## Conclusion

Both general-purpose tools gave useful security guidance and omitted specific verification requirements that RAG Lab surfaced. The observations support studying whether curated sources improve coverage of individual verification requirements and how that coverage relates to the breadth of general guidance. Establishing overall superiority would require a controlled benchmark.

Further research could examine authoritative source discovery and traceability, cross-framework reasoning, structured security requirement databases, knowledge graphs, GraphRAG and evidence-based tooling for AI-assisted development. The long-term goal is to measure whether specialized security knowledge improves the completeness, correctness and transparency of AI security guidance.
