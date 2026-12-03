# Experiment 01 — Security Knowledge Coverage

**Date:** December 3, 2026\
**Status:** Preliminary exploratory experiment

## Objective

Investigate whether a specialized, evidence-based AI security knowledge system can identify relevant security requirements that general-purpose LLMs may overlook, even when using web research.

## Method

The same question was submitted to Claude with web research and the AI Security RAG Lab application:

> I am developing a RAG-based AI application that retrieves information from uploaded documents and uses an external LLM API to generate answers.
>
> What security risks should I consider, and what specific security controls should I implement before deploying the application?
>
> Provide practical recommendations supported by identifiable security frameworks and source references.

At the time of the experiment, RAG Lab contained five authoritative security publications from OWASP, NIST and NCSC.

## Findings

Claude provided broader security recommendations covering areas such as prompt injection, access controls, external LLM providers, document processing, output validation and infrastructure security.

However, its initial response omitted OWASP AISVS 1.01 and several granular security requirements identified by RAG Lab.

Examples include:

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

Source: OWASP Artificial Intelligence Security Verification Standard (AISVS), version 1.01, pages 63–64.

These are summarized control descriptions. Their applicability depends on the system architecture and security context.

## Follow-up investigation

When challenged about the omitted requirements, Claude reported that its original research had involved only one search concerning the latest OWASP LLM Top 10 version.

Claude acknowledged that it had not directly consulted AISVS or several other frameworks referenced in its initial response.

After consulting the official AISVS material, Claude confirmed the relevance of several omitted requirements while identifying applicability limitations and areas of overlap with its original recommendations.

This revealed a potential weakness in general-purpose LLM research: an apparently comprehensive answer can omit relevant authoritative sources and requirements without making those omissions visible.

## Limitations

- This was a single exploratory comparison, not a controlled benchmark.
- Claude and RAG Lab operated with different knowledge sources and retrieval mechanisms.
- Claude's research process was self-reported, not independently audited.
- RAG Lab also omitted important security topics and produced some overly broad interpretations.
- The results do not establish that either system provides superior overall security guidance.

## Conclusion

The experiment provides preliminary evidence that curated security knowledge can complement general-purpose LLM capabilities by surfacing specific requirements that might otherwise be overlooked.

It supports further investigation into:

- Security requirement coverage and applicability.
- Authoritative source discovery and traceability.
- Cross-framework reasoning.
- Structured security requirement databases.
- Knowledge Graphs and GraphRAG.
- Evidence-based security tooling for AI-assisted development.

The long-term research objective is to determine whether specialized security intelligence can measurably improve the completeness, correctness and transparency of AI security guidance.
