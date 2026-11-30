# Annual Report Comparison Platform

# Project title: 
Annual Report Comparison & Analysis Platform.

# Project Overview

This project aims to compare and analyze the annual reports of three or more IT companies listed on the National Stock Exchange (NSE) of India.

The platform focuses on extracting comparable information from annual reports and making company analysis faster, more consistent and traceable to the original report pages.

# Problem Statement

Annual reports of IT companies can contain 200–400 pages of information. Comparing financial performance, employee statistics, client mix, geographical distribution, AI investments and business risks manually is time-consuming.

The challenge is to develop a solution that enables fast, like-for-like comparison of companies using information disclosed in their annual reports.

# Selected Companies
TSC
infosys
HCL

# Data Sources
TSC- https://www.tcs.com/content/dam/tcs/investor-relations/financial-statements/2025-26/ar/annual-report-2025-2026.pdf

INFOSYS - https://www.infosys.com/investors/reports-filings/annual-report/annual/documents/infosys-ar-26.pdf

HCL - https://www.hcltech.com/hcl-annual-report-2026/pdfs/Annual-Report-2025-26.pdf

# techstack

Language: Python

PDF Processing: PyMuPDFLoader, pdfplumber

Embeddings: BGE-M3

Vector Database: Qdrant

Search: BM25 and RRF

Reranking: BGE Reranker

LLM: DeepSeek API

Frontend: Streamlit + plotly 

Charts: Plotly