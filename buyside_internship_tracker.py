"""
Buy-Side Internship & Graduate Programme Tracker
Target: Summer 2027 / Graduate 2027-2028 | London Focus
Author: Built for Kutman Pamirov

HOW TO USE THIS FILE:
1. The FIRMS dict below contains career page URLs and API endpoints
2. Run the scraper function to check for new postings
3. Set up a cron job / GitHub Actions to run daily
4. Configure notifications (email/Telegram/Discord)

SETUP:
pip install requests beautifulsoup4 schedule

NOTE: Many firms use Greenhouse which has a free public JSON API.
For non-Greenhouse firms, you'll need requests + BeautifulSoup or selenium.
"""

import requests
import json
import os
from datetime import datetime

# =============================================================================
# FIRM DATABASE
# =============================================================================

FIRMS = {
    # =========================================================================
    # MULTI-MANAGER PLATFORMS (L/S Equity + Multi-Strategy)
    # =========================================================================
    
    "Point72": {
        "platform": "Greenhouse",
        "careers_url": "https://careers.point72.com",
        "api_url": "https://boards-api.greenhouse.io/v1/boards/point72/jobs",
        "greenhouse_board": "point72",
        "notes": "Academy Summer Internship (8 weeks, Jun-Aug). Rolling admissions. EMEA = London + Dubai.",
        "keywords": ["academy", "intern", "summer", "analyst", "graduate"],
        "strategy": "L/S Equity (fundamental)",
        "london_office": True,
    },
    
    "Citadel": {
        "platform": "Custom (Citadel portal)",
        "careers_url": "https://www.citadel.com/careers/open-opportunities/",
        "api_url": None,  # No public API - needs scraping
        "notes": "Global Quantitative Strategies, Fundamental Equities, Commodities, Credit. Separate from Citadel Securities.",
        "keywords": ["intern", "analyst", "graduate", "summer", "academy"],
        "strategy": "Multi-strategy",
        "london_office": True,
    },
    
    "Citadel Securities": {
        "platform": "Custom (Citadel Securities portal)",
        "careers_url": "https://www.citadelsecurities.com/careers/",
        "api_url": None,
        "notes": "Market making arm. Separate applications from Citadel.",
        "keywords": ["intern", "analyst", "graduate", "trading"],
        "strategy": "Market making",
        "london_office": True,
    },
    
    "Millennium Management": {
        "platform": "Custom",
        "careers_url": "https://www.mlp.com/careers/",
        "api_url": None,
        "notes": "Graduate programme runs through UBS partnership (1yr UBS + pod placement). ~265 pods globally.",
        "keywords": ["intern", "analyst", "graduate", "summer"],
        "strategy": "Multi-strategy (pods)",
        "london_office": True,
    },
    
    "Balyasny Asset Management": {
        "platform": "Greenhouse",
        "careers_url": "https://www.bamfunds.com/careers/",
        "api_url": "https://boards-api.greenhouse.io/v1/boards/balyasnyassetmanagement/jobs",
        "greenhouse_board": "balyasnyassetmanagement",
        "notes": "Bridger Program for junior analysts (equity + credit). Also MBA internships.",
        "keywords": ["bridger", "intern", "analyst", "summer", "graduate"],
        "strategy": "Multi-strategy (equity, macro, credit)",
        "london_office": True,
    },
    
    "Schonfeld Strategic Advisors": {
        "platform": "Greenhouse",
        "careers_url": "https://www.schonfeld.com/careers",
        "api_url": "https://boards-api.greenhouse.io/v1/boards/schonfeld/jobs",
        "greenhouse_board": "schonfeld",
        "notes": "Multi-manager platform. London office growing.",
        "keywords": ["intern", "analyst", "summer", "graduate"],
        "strategy": "Multi-strategy",
        "london_office": True,
    },
    
    "ExodusPoint Capital": {
        "platform": "LinkedIn / Direct",
        "careers_url": "https://www.exoduspoint.com/",
        "api_url": None,
        "notes": "Largest HF launch in history ($8.5B, 2018). London office. Less structured intern programme - check LinkedIn.",
        "keywords": ["analyst", "intern", "junior"],
        "strategy": "Multi-strategy (equities, FI, commodities)",
        "london_office": True,
    },
    
    "Marshall Wace": {
        "platform": "Custom",
        "careers_url": "https://www.mwam.com/join-us/internships/",
        "api_url": None,
        "notes": "Systematic + discretionary. Known internship programme in London across multiple teams.",
        "keywords": ["intern", "summer", "graduate", "analyst"],
        "strategy": "Systematic + discretionary L/S",
        "london_office": True,
    },
    
    # =========================================================================
    # MACRO / FIXED INCOME / CREDIT FOCUSED
    # =========================================================================
    
    "Brevan Howard": {
        "platform": "Custom",
        "careers_url": "https://www.brevanhoward.com/careers",
        "api_url": None,
        "notes": "Global macro. London, Abu Dhabi, Singapore offices. Internships in macro, AI, quant, venture, trading, risk.",
        "keywords": ["intern", "analyst", "summer", "graduate", "macro"],
        "strategy": "Global macro / rates / FX",
        "london_office": True,
    },
    
    "Sona Asset Management": {
        "platform": "Direct / Dartmouth Partners / TheRecruit",
        "careers_url": "https://sona-am.com/",
        "recruitment_partner": "https://trkr.app/campaign/sona-asset-management-uk-2025/",
        "api_url": None,
        "notes": "European credit L/S specialist. $9.3B AUM. Less structured intern programme - credit-focused. Recruited via Dartmouth Partners and TheRecruit. Requires: Maths/Econ/CS, Python, Excel.",
        "keywords": ["intern", "analyst", "credit", "summer"],
        "strategy": "European credit L/S",
        "london_office": True,
    },
    
    "Capula Investment Management": {
        "platform": "Custom",
        "careers_url": "https://www.capula.com/careers/",
        "api_url": None,
        "notes": "Macro / relative value fixed income. London HQ. One of the largest European HFs.",
        "keywords": ["intern", "analyst", "graduate", "summer"],
        "strategy": "Macro / relative value FI",
        "london_office": True,
    },
    
    "BlueCrest Capital": {
        "platform": "Custom",
        "careers_url": "https://www.bluecrestcapital.com/",
        "api_url": None,
        "notes": "Macro / systematic. Now primarily proprietary capital. London based.",
        "keywords": ["analyst", "intern"],
        "strategy": "Macro / systematic",
        "london_office": True,
    },
    
    "CQS": {
        "platform": "Custom",
        "careers_url": "https://www.cqs.com/careers",
        "api_url": None,
        "notes": "Credit multi-strategy. London HQ. Known graduate programme.",
        "keywords": ["intern", "graduate", "analyst", "credit"],
        "strategy": "Credit multi-strategy",
        "london_office": True,
    },
    
    "Cheyne Capital": {
        "platform": "Custom",
        "careers_url": "https://www.cheynecapital.com/careers/",
        "api_url": None,
        "notes": "Credit / real estate / macro. London based.",
        "keywords": ["intern", "analyst", "graduate"],
        "strategy": "Credit / real estate / macro",
        "london_office": True,
    },
    
    "PGIM Fixed Income": {
        "platform": "Workday",
        "careers_url": "https://careers.prudential.com/",
        "api_url": None,
        "notes": "Buy-side fixed income. Part of Prudential. London office. Large FI platform.",
        "keywords": ["intern", "analyst", "fixed income", "credit", "graduate"],
        "strategy": "Fixed income / credit (long-only + absolute return)",
        "london_office": True,
    },
    
    # =========================================================================
    # SELECT DISCRETIONARY / OTHER
    # =========================================================================
    
    "Rokos Capital": {
        "platform": "Custom",
        "careers_url": "https://www.rokoscapital.com/careers/",
        "api_url": None,
        "notes": "Global macro. Chris Rokos (ex-Brevan Howard). London HQ.",
        "keywords": ["intern", "analyst", "graduate", "macro"],
        "strategy": "Global macro",
        "london_office": True,
    },
    
    "Eisler Capital": {
        "platform": "Custom",
        "careers_url": "https://www.eislercapital.com/",
        "api_url": None,
        "notes": "Multi-strategy. London based. Growing rapidly.",
        "keywords": ["intern", "analyst", "graduate"],
        "strategy": "Multi-strategy",
        "london_office": True,
    },
    
    "Man Group": {
        "platform": "Workday",
        "careers_url": "https://www.man.com/careers",
        "api_url": None,
        "notes": "Largest publicly listed HF. Man AHL (quant), Man GLG (discretionary), Man Numeric. Structured graduate programmes.",
        "keywords": ["intern", "graduate", "analyst", "summer"],
        "strategy": "Multi-strategy (quant + discretionary)",
        "london_office": True,
    },
    
    "Winton Group": {
        "platform": "Greenhouse",
        "careers_url": "https://www.winton.com/careers",
        "api_url": "https://boards-api.greenhouse.io/v1/boards/winton/jobs",
        "greenhouse_board": "winton",
        "notes": "Systematic / quant. London HQ.",
        "keywords": ["intern", "analyst", "research", "graduate"],
        "strategy": "Systematic / quant",
        "london_office": True,
    },
    
    "Sculptor Capital (formerly Och-Ziff)": {
        "platform": "Custom",
        "careers_url": "https://www.sculptor.com/careers",
        "api_url": None,
        "notes": "Multi-strategy. Investing, infrastructure, client partner internships (10 weeks).",
        "keywords": ["intern", "analyst", "summer"],
        "strategy": "Multi-strategy",
        "london_office": True,
    },
    
    "D.E. Shaw": {
        "platform": "Custom",
        "careers_url": "https://www.deshaw.com/careers",
        "api_url": None,
        "notes": "Quant + discretionary. Structured internship programmes. London office.",
        "keywords": ["intern", "analyst", "fellow", "summer"],
        "strategy": "Quant + discretionary",
        "london_office": True,
    },
    
    # =========================================================================
    # ADDITIONAL MULTI-MANAGER / MULTI-STRATEGY
    # =========================================================================
    
    "Verition Fund Management": {
        "platform": "Greenhouse",
        "careers_url": "https://www.verition.com/open-positions",
        "api_url": "https://boards-api.greenhouse.io/v1/boards/veritiongroupllc/jobs",
        "greenhouse_board": "veritiongroupllc",
        "notes": "Multi-strategy (Credit, FI Macro, Convertible Vol Arb, Event Driven, Equity L/S, Quant). London internships available.",
        "keywords": ["intern", "analyst", "summer", "credit", "macro"],
        "strategy": "Multi-strategy",
        "london_office": True,
    },
    
    "Walleye Capital": {
        "platform": "Custom",
        "careers_url": "https://www.walleyecapital.com/careers",
        "api_url": None,
        "notes": "Multi-strategy, growing London presence. Primarily US-based but expanding aggressively.",
        "keywords": ["intern", "analyst", "summer"],
        "strategy": "Multi-strategy",
        "london_office": True,
    },
    
    "Hudson Bay Capital": {
        "platform": "Custom",
        "careers_url": "https://www.hudsonbaycapital.com/careers",
        "api_url": None,
        "notes": "Multi-strategy. London office.",
        "keywords": ["intern", "analyst", "summer", "graduate"],
        "strategy": "Multi-strategy",
        "london_office": True,
    },
    
    "Bobby Jain Capital (Jain Global)": {
        "platform": "Custom",
        "careers_url": None,
        "api_url": None,
        "notes": "Launched 2024, largest HF launch attempt. $5B+ AUM. London office. Monitor LinkedIn for openings.",
        "keywords": ["analyst", "intern"],
        "strategy": "Multi-strategy",
        "london_office": True,
    },
    
    # =========================================================================
    # ADDITIONAL MACRO / RATES / FX
    # =========================================================================
    
    "Capula Investment Management": {
        "platform": "Workable",
        "careers_url": "https://careers.capulaglobal.com/",
        "api_url": "https://apply.workable.com/capula-investment-management-ltd/",
        "notes": "$32B AUM. Macro / relative value FI. London HQ. Trading & Research summer internship. 2027 apps open April 2026. Quant-heavy: requires maths/physics/CS background.",
        "keywords": ["intern", "analyst", "graduate", "summer", "trading", "research"],
        "strategy": "Macro / relative value FI",
        "london_office": True,
    },
    
    "Rokos Capital Management": {
        "platform": "Custom",
        "careers_url": "https://www.rokoscapital.com/careers/",
        "api_url": None,
        "notes": "Global macro. Chris Rokos (ex-Brevan Howard). London HQ. $16B+ AUM.",
        "keywords": ["intern", "analyst", "graduate", "macro"],
        "strategy": "Global macro",
        "london_office": True,
    },
    
    "Caxton Associates": {
        "platform": "Custom",
        "careers_url": "https://www.caxton.com/careers",
        "api_url": None,
        "notes": "Global macro. London office. Founded by Bruce Kovner.",
        "keywords": ["intern", "analyst", "graduate", "macro"],
        "strategy": "Global macro",
        "london_office": True,
    },
    
    "Tudor Investment Corp": {
        "platform": "Custom",
        "careers_url": "https://www.tudorfunds.com/careers",
        "api_url": None,
        "notes": "Global macro / systematic. Paul Tudor Jones. London office.",
        "keywords": ["intern", "analyst", "summer"],
        "strategy": "Global macro / systematic",
        "london_office": True,
    },
    
    "Systematica Investments": {
        "platform": "Custom",
        "careers_url": "https://www.systematica.com/careers/",
        "api_url": None,
        "notes": "Systematic macro / trend following. Leda Braga. London/Geneva.",
        "keywords": ["intern", "analyst", "researcher"],
        "strategy": "Systematic macro",
        "london_office": True,
    },
    
    "Aspect Capital": {
        "platform": "Custom",
        "careers_url": "https://www.aspectcapital.com/careers",
        "api_url": None,
        "notes": "Systematic / trend following. London HQ.",
        "keywords": ["intern", "analyst", "graduate", "researcher"],
        "strategy": "Systematic / CTA",
        "london_office": True,
    },
    
    "BlueCrest Capital": {
        "platform": "Custom",
        "careers_url": "https://www.bluecrestcapital.com/",
        "api_url": None,
        "notes": "Macro / systematic. Now primarily proprietary capital. London based. Michael Platt.",
        "keywords": ["analyst", "intern"],
        "strategy": "Macro / systematic",
        "london_office": True,
    },
    
    # =========================================================================
    # CREDIT / DISTRESSED / EVENT-DRIVEN
    # =========================================================================
    
    "CQS": {
        "platform": "Custom",
        "careers_url": "https://www.cqs.com/careers",
        "api_url": None,
        "notes": "Credit multi-strategy. London HQ. Sir Michael Hintze. Known graduate programme.",
        "keywords": ["intern", "graduate", "analyst", "credit"],
        "strategy": "Credit multi-strategy",
        "london_office": True,
    },
    
    "Cheyne Capital": {
        "platform": "Custom",
        "careers_url": "https://www.cheynecapital.com/careers/",
        "api_url": None,
        "notes": "Credit / real estate / macro. London based.",
        "keywords": ["intern", "analyst", "graduate"],
        "strategy": "Credit / real estate / macro",
        "london_office": True,
    },
    
    "GoldenTree Asset Management": {
        "platform": "Custom",
        "careers_url": "https://www.goldentreeam.com/careers",
        "api_url": None,
        "notes": "Credit-focused. $45B+ AUM. London office. High yield, leveraged loans, distressed.",
        "keywords": ["intern", "analyst", "credit", "graduate"],
        "strategy": "Credit (HY, loans, distressed)",
        "london_office": True,
    },
    
    "Anchorage Capital Group": {
        "platform": "Custom",
        "careers_url": "https://www.anchoragecap.com/careers",
        "api_url": None,
        "notes": "Credit / distressed. London office.",
        "keywords": ["intern", "analyst", "credit"],
        "strategy": "Credit / distressed",
        "london_office": True,
    },
    
    "Hayfin Capital Management": {
        "platform": "Custom",
        "careers_url": "https://www.hayfin.com/careers/",
        "api_url": None,
        "notes": "Private credit / direct lending. London HQ. $40B+ AUM. One of Europe's largest private credit managers.",
        "keywords": ["intern", "analyst", "graduate", "credit"],
        "strategy": "Private credit / direct lending",
        "london_office": True,
    },
    
    "Permira Credit": {
        "platform": "Custom",
        "careers_url": "https://www.permira.com/careers",
        "api_url": None,
        "notes": "Direct lending / CLOs / credit. Part of Permira. London based.",
        "keywords": ["intern", "analyst", "credit", "graduate"],
        "strategy": "Private credit",
        "london_office": True,
    },
    
    "Selwood Asset Management": {
        "platform": "Custom",
        "careers_url": "https://www.selwoodam.com/",
        "api_url": None,
        "notes": "European credit. London based. Smaller firm.",
        "keywords": ["analyst", "intern", "credit"],
        "strategy": "European credit",
        "london_office": True,
    },
    
    "Sculptor Capital (formerly Och-Ziff)": {
        "platform": "Custom",
        "careers_url": "https://www.sculptor.com/careers",
        "api_url": None,
        "notes": "Multi-strategy. Investing, infrastructure, client partner internships (10 weeks). London + NY.",
        "keywords": ["intern", "analyst", "summer"],
        "strategy": "Multi-strategy / credit",
        "london_office": True,
    },
    
    "Oceanwood Capital Management": {
        "platform": "Custom",
        "careers_url": "https://www.oceanwood.com/",
        "api_url": None,
        "notes": "European event-driven / credit. London based. ~$3B AUM.",
        "keywords": ["analyst", "intern"],
        "strategy": "Event-driven / credit",
        "london_office": True,
    },
    
    # =========================================================================
    # QUANT / SYSTEMATIC
    # =========================================================================
    
    "Two Sigma": {
        "platform": "Greenhouse",
        "careers_url": "https://www.twosigma.com/careers/",
        "api_url": "https://boards-api.greenhouse.io/v1/boards/twosigma/jobs",
        "greenhouse_board": "twosigma",
        "notes": "Quant. London office. Structured internships.",
        "keywords": ["intern", "analyst", "summer", "fellow"],
        "strategy": "Quantitative",
        "london_office": True,
    },
    
    "AQR Capital Management": {
        "platform": "Custom",
        "careers_url": "https://www.aqr.com/Careers",
        "api_url": None,
        "notes": "Quant / systematic. London office. Factor investing, alt risk premia.",
        "keywords": ["intern", "analyst", "summer", "associate"],
        "strategy": "Quantitative / systematic",
        "london_office": True,
    },
    
    "WorldQuant": {
        "platform": "Custom",
        "careers_url": "https://www.worldquant.com/career-listing/",
        "api_url": None,
        "notes": "Quant. London office. Also WorldQuant University (free courses). Affiliated with Millennium.",
        "keywords": ["intern", "analyst", "researcher"],
        "strategy": "Quantitative",
        "london_office": True,
    },
    
    "Squarepoint Capital": {
        "platform": "Custom",
        "careers_url": "https://www.squarepoint-capital.com/careers",
        "api_url": None,
        "notes": "Quant. London office. Graduate programme and ongoing internships.",
        "keywords": ["intern", "analyst", "graduate", "researcher"],
        "strategy": "Quantitative",
        "london_office": True,
    },
    
    "Winton Group": {
        "platform": "Greenhouse",
        "careers_url": "https://www.winton.com/careers",
        "api_url": "https://boards-api.greenhouse.io/v1/boards/winton/jobs",
        "greenhouse_board": "winton",
        "notes": "Systematic / quant. London HQ. David Harding.",
        "keywords": ["intern", "analyst", "research", "graduate"],
        "strategy": "Systematic / quant",
        "london_office": True,
    },
    
    "Jane Street": {
        "platform": "Custom",
        "careers_url": "https://www.janestreet.com/join-jane-street/open-roles/",
        "api_url": None,
        "notes": "KEY: Has Fundamental Analyst 2027 Summer Internship (traditional stock analysis + quant). Also Sales & Trading internship. London office. 10-12 weeks.",
        "keywords": ["intern", "fundamental", "trader", "summer", "analyst", "sales"],
        "strategy": "Market making / prop trading / fundamental research",
        "london_office": True,
    },
    
    "Susquehanna International Group (SIG)": {
        "platform": "Custom",
        "careers_url": "https://careers.sig.com/",
        "api_url": None,
        "notes": "Options market maker / prop trading. London office. Known for game theory approach. Trading internships.",
        "keywords": ["intern", "trader", "summer", "analyst"],
        "strategy": "Options / derivatives trading",
        "london_office": True,
    },
    
    "Optiver": {
        "platform": "Custom",
        "careers_url": "https://optiver.com/working-at-optiver/career-opportunities/",
        "api_url": None,
        "notes": "Market maker. Amsterdam HQ but London office. Trading internships. Hired 299 interns in 2024.",
        "keywords": ["intern", "trader", "summer", "graduate"],
        "strategy": "Market making / derivatives",
        "london_office": True,
    },
    
    "IMC Trading": {
        "platform": "Custom",
        "careers_url": "https://careers.imc.com/",
        "api_url": None,
        "notes": "Amsterdam-based market maker. London office. Derivatives / systematic.",
        "keywords": ["intern", "trader", "summer", "graduate"],
        "strategy": "Market making / systematic",
        "london_office": True,
    },
    
    "Flow Traders": {
        "platform": "Custom",
        "careers_url": "https://www.flowtraders.com/careers",
        "api_url": None,
        "notes": "Amsterdam-based. London office. ETF / ETP market making. Publicly listed.",
        "keywords": ["intern", "trader", "summer", "graduate"],
        "strategy": "ETF market making",
        "london_office": True,
    },
    
    "DRW": {
        "platform": "Custom",
        "careers_url": "https://drw.com/careers/",
        "api_url": None,
        "notes": "Prop trading. London office. Fixed income, commodities, crypto. 1600+ employees.",
        "keywords": ["intern", "trader", "summer", "analyst"],
        "strategy": "Prop trading (FI, commodities, crypto)",
        "london_office": True,
    },
    
    "Hudson River Trading (HRT)": {
        "platform": "Custom",
        "careers_url": "https://www.hudsonrivertrading.com/careers/",
        "api_url": None,
        "notes": "Quant / algo trading. London office. Extremely selective.",
        "keywords": ["intern", "researcher", "summer"],
        "strategy": "Algorithmic trading",
        "london_office": True,
    },
    
    "Five Rings Capital": {
        "platform": "Custom",
        "careers_url": "https://fiverings.com/careers/",
        "api_url": None,
        "notes": "Jane Street spinout. London office. Quant research / trading.",
        "keywords": ["intern", "researcher", "trader", "summer"],
        "strategy": "Quant trading",
        "london_office": True,
    },
    
    "Maven Securities": {
        "platform": "Custom",
        "careers_url": "https://www.mavensecurities.com/careers/",
        "api_url": None,
        "notes": "Volatility trading / options. London HQ. Graduate programme.",
        "keywords": ["intern", "trader", "graduate", "summer"],
        "strategy": "Volatility / options trading",
        "london_office": True,
    },
    
    "XTX Markets": {
        "platform": "Custom",
        "careers_url": "https://www.xtxmarkets.com/careers/",
        "api_url": None,
        "notes": "Algo / ML-driven market maker. London HQ. Major GPU infrastructure. Highly quant.",
        "keywords": ["intern", "researcher", "summer"],
        "strategy": "Algorithmic market making",
        "london_office": True,
    },
    
    "G-Research": {
        "platform": "Custom",
        "careers_url": "https://www.gresearch.com/join-us/",
        "api_url": None,
        "notes": "Quant research firm. London HQ. Structured internships and graduate programmes.",
        "keywords": ["intern", "researcher", "graduate", "summer"],
        "strategy": "Quantitative research",
        "london_office": True,
    },
    
    "Quadrature Capital": {
        "platform": "Custom",
        "careers_url": "https://www.quadrature.ai/careers/",
        "api_url": None,
        "notes": "Systematic / ML. London. Secretive. High comp. Thousands of GPUs.",
        "keywords": ["intern", "researcher"],
        "strategy": "Systematic / ML trading",
        "london_office": True,
    },
    
    "Jump Trading": {
        "platform": "Custom",
        "careers_url": "https://www.jumptrading.com/careers/",
        "api_url": None,
        "notes": "HFT / prop trading. London office. Fixed income historically.",
        "keywords": ["intern", "trader", "researcher", "summer"],
        "strategy": "HFT / prop trading",
        "london_office": True,
    },
    
    "Man Group": {
        "platform": "Workday",
        "careers_url": "https://www.man.com/careers",
        "api_url": None,
        "notes": "Largest publicly listed HF. Man AHL (quant), Man GLG (discretionary), Man Numeric. Structured graduate programmes. London HQ.",
        "keywords": ["intern", "graduate", "analyst", "summer"],
        "strategy": "Multi-strategy (quant + discretionary)",
        "london_office": True,
    },
    
    # =========================================================================
    # BUY-SIDE ASSET MANAGERS (FI / CREDIT FOCUS)
    # =========================================================================
    
    "PIMCO": {
        "platform": "Workday",
        "careers_url": "https://pimco.wd1.myworkdayjobs.com/pimco-careers",
        "api_url": None,
        "notes": "Largest active FI manager globally. London office. Structured analyst programme.",
        "keywords": ["intern", "analyst", "graduate", "summer"],
        "strategy": "Fixed income / credit (active)",
        "london_office": True,
    },
    
    "M&G Investments": {
        "platform": "Custom",
        "careers_url": "https://www.mandg.com/careers",
        "api_url": None,
        "notes": "Major UK asset manager. FI / credit / equities. London HQ. Graduate scheme.",
        "keywords": ["intern", "graduate", "analyst", "credit", "fixed income"],
        "strategy": "Multi-asset (strong FI/credit)",
        "london_office": True,
    },
    
    "BlueBay (RBC GAM)": {
        "platform": "Custom",
        "careers_url": "https://www.bluebay.com/en/careers/",
        "api_url": None,
        "notes": "European credit specialist. Now part of RBC GAM. London based.",
        "keywords": ["intern", "analyst", "graduate", "credit"],
        "strategy": "European credit",
        "london_office": True,
    },
    
    "PGIM Fixed Income": {
        "platform": "Workday",
        "careers_url": "https://careers.prudential.com/",
        "api_url": None,
        "notes": "Buy-side fixed income. Part of Prudential. London office. Large FI platform.",
        "keywords": ["intern", "analyst", "fixed income", "credit", "graduate"],
        "strategy": "Fixed income / credit",
        "london_office": True,
    },
    
    "Muzinich & Co": {
        "platform": "Custom",
        "careers_url": "https://www.muzinich.com/careers",
        "api_url": None,
        "notes": "Corporate credit specialist. London office. $35B+ AUM.",
        "keywords": ["intern", "analyst", "credit", "graduate"],
        "strategy": "Corporate credit",
        "london_office": True,
    },
    
    "TwentyFour Asset Management": {
        "platform": "Custom",
        "careers_url": "https://www.twentyfouram.com/careers",
        "api_url": None,
        "notes": "Fixed income specialist. Part of Vontobel. London HQ.",
        "keywords": ["intern", "analyst", "graduate"],
        "strategy": "Fixed income",
        "london_office": True,
    },
    
    # =========================================================================
    # OTHER NOTABLE LONDON-BASED FUNDS
    # =========================================================================
    
    "Bridgewater Associates": {
        "platform": "Custom",
        "careers_url": "https://www.bridgewater.com/careers",
        "api_url": None,
        "notes": "Largest HF globally. Investment associate intern programme. Primarily CT-based but London office exists.",
        "keywords": ["intern", "associate", "analyst"],
        "strategy": "Global macro / systematic",
        "london_office": True,
    },
    
    "Lansdowne Partners": {
        "platform": "Custom",
        "careers_url": "https://www.lansdownepartners.com/",
        "api_url": None,
        "notes": "L/S equity. London HQ. One of Europe's oldest HFs. Less structured recruiting.",
        "keywords": ["analyst", "intern"],
        "strategy": "L/S equity",
        "london_office": True,
    },
    
    "TCI Fund Management": {
        "platform": "Custom",
        "careers_url": "https://www.tcifund.com/",
        "api_url": None,
        "notes": "Activist / concentrated equity. Chris Hohn. London. Rarely hires juniors but worth monitoring.",
        "keywords": ["analyst", "intern"],
        "strategy": "Activist / concentrated equity",
        "london_office": True,
    },
    
    "Egerton Capital": {
        "platform": "Custom",
        "careers_url": "https://www.egertoncap.com/",
        "api_url": None,
        "notes": "L/S equity. London. One of Europe's top-performing equity funds. Small team, rare openings.",
        "keywords": ["analyst", "intern"],
        "strategy": "L/S equity",
        "london_office": True,
    },
    
    "Odey Asset Management": {
        "platform": "Custom",
        "careers_url": "https://www.odey.com/",
        "api_url": None,
        "notes": "Macro / equity. London. Restructured post-2023. Monitor for new entity openings.",
        "keywords": ["analyst", "intern"],
        "strategy": "Macro / equity",
        "london_office": True,
    },
    
    "Gladstone Capital Management": {
        "platform": "Custom",
        "careers_url": None,
        "api_url": None,
        "notes": "European equities. London. Small team. Monitor LinkedIn.",
        "keywords": ["analyst"],
        "strategy": "European equities",
        "london_office": True,
    },
    
    "Arrowgrass Capital Partners": {
        "platform": "Custom",
        "careers_url": None,
        "api_url": None,
        "notes": "Multi-strategy / event-driven. London. Monitor LinkedIn.",
        "keywords": ["analyst", "intern"],
        "strategy": "Multi-strategy / event-driven",
        "london_office": True,
    },
    
    "Ares Management (Credit)": {
        "platform": "Workday",
        "careers_url": "https://www.aresmgmt.com/careers",
        "api_url": None,
        "notes": "Major alternative credit manager. London office. $450B+ AUM firm-wide. Credit, direct lending, CLOs.",
        "keywords": ["intern", "analyst", "credit", "graduate", "summer"],
        "strategy": "Credit / direct lending",
        "london_office": True,
    },
    
    "Apollo Global Management (Credit)": {
        "platform": "Workday",
        "careers_url": "https://www.apollo.com/careers",
        "api_url": None,
        "notes": "Major alternative manager. Credit arm very active. London office.",
        "keywords": ["intern", "analyst", "credit", "graduate", "summer"],
        "strategy": "Credit / PE / multi-asset",
        "london_office": True,
    },
    
    "Angelo Gordon (TPG)": {
        "platform": "Custom",
        "careers_url": "https://www.angelogordon.com/careers",
        "api_url": None,
        "notes": "Credit / distressed / real estate. Now part of TPG. London office.",
        "keywords": ["intern", "analyst", "credit"],
        "strategy": "Credit / distressed",
        "london_office": True,
    },
    
    # =========================================================================
    # ACTIVIST / EVENT-DRIVEN / DISTRESSED (LONDON)
    # =========================================================================
    
    "Elliott Management": {
        "platform": "Custom",
        "careers_url": "https://www.elliottmgmt.com/careers/",
        "api_url": None,
        "notes": "Activist / distressed / event-driven. Paul Singer. London office. One of the largest activist funds globally. Does hire analysts.",
        "keywords": ["intern", "analyst", "graduate"],
        "strategy": "Activist / distressed / event-driven",
        "london_office": True,
    },
    
    "Third Point": {
        "platform": "Custom",
        "careers_url": "https://www.thirdpoint.com/careers",
        "api_url": None,
        "notes": "Activist / event-driven. Dan Loeb. London office.",
        "keywords": ["intern", "analyst"],
        "strategy": "Activist / event-driven",
        "london_office": True,
    },
    
    "Pershing Square Capital": {
        "platform": "Custom",
        "careers_url": "https://pershingsquareholdings.com/",
        "api_url": None,
        "notes": "Activist / concentrated equity. Bill Ackman. London-listed (PSH). Rarely hires juniors directly but worth monitoring.",
        "keywords": ["analyst", "intern"],
        "strategy": "Activist / concentrated equity",
        "london_office": True,
    },
    
    "Davidson Kempner Capital": {
        "platform": "Custom",
        "careers_url": "https://www.davidsonkempner.com/careers",
        "api_url": None,
        "notes": "Event-driven / distressed. London office. $37B+ AUM.",
        "keywords": ["intern", "analyst", "graduate", "summer"],
        "strategy": "Event-driven / distressed",
        "london_office": True,
    },
    
    "York Capital Management": {
        "platform": "Custom",
        "careers_url": "https://www.yorkcapital.com/",
        "api_url": None,
        "notes": "Event-driven / credit. London office.",
        "keywords": ["analyst", "intern"],
        "strategy": "Event-driven / credit",
        "london_office": True,
    },
    
    "Toscafund Asset Management": {
        "platform": "Custom",
        "careers_url": "https://www.toscafund.com/",
        "api_url": None,
        "notes": "Activist / value. London HQ. UK-focused equity. Martin Hughes.",
        "keywords": ["analyst", "intern"],
        "strategy": "Activist / value equity",
        "london_office": True,
    },
    
    # =========================================================================
    # ADDITIONAL CREDIT / SPECIALIST (LONDON)
    # =========================================================================
    
    "Algebris Investments": {
        "platform": "Custom",
        "careers_url": "https://www.algebris.com/careers/",
        "api_url": None,
        "notes": "Credit / financials specialist. London HQ. Davide Serra. Known to hire juniors. FI and equity strategies focused on financial sector.",
        "keywords": ["intern", "analyst", "graduate", "credit"],
        "strategy": "Credit / financial sector specialist",
        "london_office": True,
    },
    
    "Diameter Capital Partners": {
        "platform": "Custom",
        "careers_url": "https://www.yourdiameter.com/",
        "api_url": None,
        "notes": "Credit / distressed. London office. Scott Goodwin (ex-Carlyle). Growing fast.",
        "keywords": ["analyst", "intern", "credit"],
        "strategy": "Credit / distressed",
        "london_office": True,
    },
    
    "Beach Point Capital Management": {
        "platform": "Custom",
        "careers_url": "https://www.beachpointcapital.com/",
        "api_url": None,
        "notes": "Credit. London office. $15B+ AUM.",
        "keywords": ["analyst", "intern", "credit"],
        "strategy": "Credit",
        "london_office": True,
    },
    
    "Marble Bar Asset Management": {
        "platform": "Custom",
        "careers_url": None,
        "api_url": None,
        "notes": "Credit. London. Monitor LinkedIn for openings.",
        "keywords": ["analyst", "credit"],
        "strategy": "Credit",
        "london_office": True,
    },
    
    "Holocene Advisors": {
        "platform": "Custom",
        "careers_url": "https://www.holoceneadvisors.com/",
        "api_url": None,
        "notes": "Multi-strategy. Brandon Haley (ex-Citadel). London office.",
        "keywords": ["analyst", "intern"],
        "strategy": "Multi-strategy",
        "london_office": True,
    },
    
    "Segantii Capital": {
        "platform": "Custom",
        "careers_url": "https://www.segantii.com/",
        "api_url": None,
        "notes": "Asia-focused but London office. Event-driven / relative value.",
        "keywords": ["analyst", "intern"],
        "strategy": "Event-driven / Asia",
        "london_office": True,
    },
}

# =============================================================================
# AGGREGATOR SITES TO ALSO MONITOR
# =============================================================================

AGGREGATORS = {
    "efinancialcareers": "https://www.efinancialcareers.com/jobs/hedge-fund-internship-london",
    "the_trackr": "https://app.the-trackr.com/",
    "dartmouth_partners": "https://www.dartmouth.co.uk/",
    "simplify_jobs": "https://simplify.jobs/",
    "gradcracker": "https://www.gradcracker.com/",
    "targetjobs": "https://targetjobs.co.uk/",
    "bright_network": "https://www.brightnetwork.co.uk/",
}

# =============================================================================
# EVENT MONITORING
# =============================================================================

# Keywords for detecting office events, networking, insight days etc.
EVENT_KEYWORDS = [
    "insight day", "insight week", "open day", "open evening",
    "networking event", "networking evening", "networking dinner",
    "campus event", "university event", "student event",
    "future of finance", "women in finance", "diversity event",
    "case competition", "stock pitch competition", "national case",
    "info session", "information session", "coffee chat",
    "fireside chat", "speaker series", "panel discussion",
    "meet the team", "office visit", "office tour",
    "hackathon", "datathon", "coding challenge",
    "accelerator", "discovery day", "taster day",
    "webinar", "virtual event", "career event",
    "spring week", "spring insight", "easter programme",
    "winter insight", "christmas event",
]

# Firms known for structured pre-internship events (monitor these extra closely)
FIRMS_WITH_EVENTS = {
    "Point72": {
        "event_urls": [
            "https://point72.com/blog/category/careers/",
            "https://point72.com/students-early-career/",
        ],
        "known_events": ["Future of Finance Accelerator", "National Case Competition", "Insight Week"],
    },
    "Citadel": {
        "event_urls": [
            "https://www.citadel.com/careers/students/",
        ],
        "known_events": ["Discover Citadel", "Terminal", "Launch"],
    },
    "Citadel Securities": {
        "event_urls": [
            "https://www.citadelsecurities.com/careers/students/",
        ],
        "known_events": ["Discover Citadel Securities"],
    },
    "Marshall Wace": {
        "event_urls": [
            "https://www.mwam.com/join-us/",
        ],
        "known_events": ["Spring Insight Week"],
    },
    "Brevan Howard": {
        "event_urls": [
            "https://www.brevanhoward.com/careers",
        ],
        "known_events": ["Insight Week"],
    },
    "Millennium Management": {
        "event_urls": [
            "https://www.mlp.com/careers/students/",
        ],
        "known_events": ["Quantitative Development Programme", "Women in Investing"],
    },
    "Jane Street": {
        "event_urls": [
            "https://www.janestreet.com/join-jane-street/programs-and-events/",
        ],
        "known_events": ["FTTP", "FOCUS", "IN FOCUS", "Trading and Technology Workshop"],
    },
    "D.E. Shaw": {
        "event_urls": [
            "https://www.deshaw.com/careers",
        ],
        "known_events": ["Discovery Fellowship", "Latitude"],
    },
    "Man Group": {
        "event_urls": [
            "https://www.man.com/careers",
        ],
        "known_events": ["Spring Week", "Insight Programme"],
    },
    "Capula Investment Management": {
        "event_urls": [
            "https://careers.capulaglobal.com/",
        ],
        "known_events": ["Insight Day"],
    },
    "Two Sigma": {
        "event_urls": [
            "https://www.twosigma.com/careers/",
        ],
        "known_events": ["PhD Fellowship", "Freshman Discovery"],
    },
    "Optiver": {
        "event_urls": [
            "https://optiver.com/working-at-optiver/career-opportunities/",
        ],
        "known_events": ["Ready Trader Go Competition", "Insight Day"],
    },
    "SIG (Susquehanna)": {
        "event_urls": [
            "https://careers.sig.com/",
        ],
        "known_events": ["Discovery Day"],
    },
    "Balyasny Asset Management": {
        "event_urls": [
            "https://www.bamfunds.com/careers/",
        ],
        "known_events": ["Atlas Programme"],
    },
}

# Event aggregator URLs to monitor
EVENT_AGGREGATORS = {
    "bright_network_events": "https://www.brightnetwork.co.uk/events/",
    "targetjobs_events": "https://targetjobs.co.uk/events",
    "efinancialcareers_events": "https://www.efinancialcareers.com/events",
    "meetup_finance_london": "https://www.meetup.com/find/?keywords=finance+hedge+fund&location=London",
    "eventbrite_finance_london": "https://www.eventbrite.co.uk/d/united-kingdom--london/hedge-fund/",
}


def check_for_events(url, firm_name):
    """
    Scan a firm's careers/events page for event-related keywords.
    Only flags events if London-related terms are also present.
    Returns list of detected event mentions.
    """
    from bs4 import BeautifulSoup
    
    LONDON_TERMS = ["london", "emea", "united kingdom", "uk office", "europe"]
    
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        text = soup.get_text().lower()
        
        found_events = [kw for kw in EVENT_KEYWORDS if kw in text]
        london_present = any(term in text for term in LONDON_TERMS)
        
        if found_events and london_present:
            return {
                "firm": firm_name,
                "url": url,
                "events_detected": found_events,
                "location_confirmed": "London/EMEA",
                "checked_at": datetime.now().isoformat(),
            }
        return None
    
    except Exception as e:
        print(f"Error checking events for {firm_name}: {e}")
        return None


def run_event_scan():
    """Scan all firms with known events for new event postings."""
    print(f"\n{'='*60}")
    print(f"EVENT SCAN | {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*60}\n")
    
    all_events = []
    
    for firm_name, info in FIRMS_WITH_EVENTS.items():
        for url in info["event_urls"]:
            print(f"Checking {firm_name} for events...")
            result = check_for_events(url, firm_name)
            if result:
                all_events.append(result)
                print(f"  EVENTS FOUND: {result['events_detected']}")
            else:
                print(f"  No events detected.")
    
    # Also check event aggregators
    print(f"\nChecking event aggregators...")
    for name, url in EVENT_AGGREGATORS.items():
        result = check_for_events(url, name)
        if result:
            all_events.append(result)
            print(f"  {name}: {result['events_detected']}")
    
    print(f"\n{'='*60}")
    print(f"EVENT SCAN COMPLETE | {len(all_events)} firms with events detected")
    print(f"{'='*60}\n")
    
    return all_events

# =============================================================================
# SCRAPER: GREENHOUSE API (FREE, NO AUTH REQUIRED)
# =============================================================================

def check_greenhouse_jobs(board_token, firm_name, keywords):
    """
    Check Greenhouse job board API for new postings.
    This works for: Point72, Balyasny, Schonfeld, Winton, and any other 
    Greenhouse-hosted career page.
    
    API docs: https://developers.greenhouse.io/job-board.html
    No authentication needed - public data.
    """
    url = f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        matching_jobs = []
        for job in data.get("jobs", []):
            title = job.get("title", "").lower()
            location = job.get("location", {}).get("name", "").lower()
            
            # Filter by keywords and London/EMEA location
            keyword_match = any(kw in title for kw in keywords)
            london_match = any(term in location for term in ["london", "emea", "uk", "united kingdom", "europe"])
            
            if keyword_match and london_match:
                matching_jobs.append({
                    "firm": firm_name,
                    "title": job["title"],
                    "location": job["location"]["name"],
                    "url": job.get("absolute_url", ""),
                    "updated_at": job.get("updated_at", ""),
                    "id": job.get("id", ""),
                })
        
        return matching_jobs
    
    except Exception as e:
        print(f"Error checking {firm_name}: {e}")
        return []


def check_generic_careers_page(url, firm_name, keywords):
    """
    Scrape a generic careers page for keyword matches.
    Use this for firms without Greenhouse API.
    For JS-heavy pages (Workday, custom portals), use selenium instead.
    Only flags results if London-related terms are also present on the page.
    """
    from bs4 import BeautifulSoup
    
    LONDON_TERMS = ["london", "emea", "united kingdom", "uk office", "europe"]
    
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        text = soup.get_text().lower()
        
        # Must match both role keywords AND London location
        role_matches = [kw for kw in keywords if kw in text]
        london_present = any(term in text for term in LONDON_TERMS)
        
        if role_matches and london_present:
            return {
                "firm": firm_name,
                "url": url,
                "keywords_found": role_matches,
                "location_confirmed": "London/EMEA",
                "checked_at": datetime.now().isoformat(),
            }
        return None
    
    except Exception as e:
        print(f"Error checking {firm_name}: {e}")
        return None


# =============================================================================
# NOTIFICATION LAYER
# =============================================================================

def send_telegram_notification(bot_token, chat_id, message):
    """Send notification via Telegram bot."""
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}
    requests.post(url, json=payload)


def send_email_notification(sender, password, recipient, subject, body):
    """Send notification via email (Gmail example)."""
    import smtplib
    from email.mime.text import MIMEText
    
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, recipient, msg.as_string())


# =============================================================================
# MAIN SCANNER
# =============================================================================

def run_scan():
    """Run full scan across all firms."""
    print(f"\n{'='*60}")
    print(f"BUY-SIDE INTERNSHIP SCAN | {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*60}\n")
    
    all_results = []
    
    # 1. Check Greenhouse-based firms (API)
    greenhouse_firms = {k: v for k, v in FIRMS.items() if v["platform"] == "Greenhouse"}
    
    for firm_name, info in greenhouse_firms.items():
        print(f"Checking {firm_name} (Greenhouse API)...")
        jobs = check_greenhouse_jobs(
            info["greenhouse_board"], 
            firm_name, 
            info["keywords"]
        )
        if jobs:
            all_results.extend(jobs)
            for job in jobs:
                print(f"  FOUND: {job['title']} | {job['location']}")
        else:
            print(f"  No matching openings.")
    
    # 2. Check other firms (scraping)
    other_firms = {k: v for k, v in FIRMS.items() if v["platform"] != "Greenhouse"}
    
    for firm_name, info in other_firms.items():
        print(f"Checking {firm_name} (web scrape)...")
        result = check_generic_careers_page(
            info["careers_url"],
            firm_name,
            info["keywords"]
        )
        if result:
            all_results.append(result)
            print(f"  KEYWORDS FOUND: {result['keywords_found']}")
        else:
            print(f"  No matching keywords.")
    
    # 3. Summary
    print(f"\n{'='*60}")
    print(f"SCAN COMPLETE | {len(all_results)} potential matches found")
    print(f"{'='*60}\n")
    
    return all_results


# =============================================================================
# PERSISTENCE: Track seen jobs to detect NEW postings
# =============================================================================

SEEN_JOBS_FILE = "seen_jobs.json"

def load_seen_jobs():
    try:
        with open(SEEN_JOBS_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_seen_jobs(seen):
    with open(SEEN_JOBS_FILE, "w") as f:
        json.dump(seen, f, indent=2)

def detect_new_jobs(results):
    """Compare scan results against previously seen jobs."""
    seen = load_seen_jobs()
    new_jobs = []
    
    for job in results:
        job_id = f"{job.get('firm', '')}_{job.get('id', job.get('url', ''))}"
        if job_id not in seen:
            new_jobs.append(job)
            seen[job_id] = {
                "first_seen": datetime.now().isoformat(),
                "details": job,
            }
    
    save_seen_jobs(seen)
    return new_jobs


# =============================================================================
# SCHEDULING (run daily)
# =============================================================================
# 
# Option 1: Use schedule library
#   import schedule
#   schedule.every().day.at("08:00").do(run_scan)
#   while True:
#       schedule.run_pending()
#       time.sleep(60)
#
# Option 2: Use cron (Linux/Mac)
#   crontab -e
#   0 8 * * * /usr/bin/python3 /path/to/this_file.py
#
# Option 3: GitHub Actions (free, runs in cloud)
#   Create .github/workflows/scan.yml:
#   name: Daily HF Scan
#   on:
#     schedule:
#       - cron: '0 8 * * *'
#   jobs:
#     scan:
#       runs-on: ubuntu-latest
#       steps:
#         - uses: actions/checkout@v3
#         - uses: actions/setup-python@v4
#           with:
#             python-version: '3.11'
#         - run: pip install requests beautifulsoup4
#         - run: python scraper.py
# =============================================================================


if __name__ == "__main__":
    # 1. Scan for internship/graduate openings
    results = run_scan()
    new = detect_new_jobs(results)
    
    if new:
        print(f"\n*** {len(new)} NEW POSTING(S) DETECTED ***")
        for job in new:
            print(f"  -> {job}")
    else:
        print("\nNo new postings since last scan.")
    
    # 2. Scan for events
    events = run_event_scan()
    
    if events:
        print(f"\n*** {len(events)} FIRMS WITH EVENTS DETECTED ***")
        for event in events:
            print(f"  -> {event['firm']}: {event['events_detected']}")
    
    # 3. Build daily report
    report_lines = []
    report_lines.append(f"🔍 BUY-SIDE TRACKER | {datetime.now().strftime('%d %b %Y')}")
    report_lines.append("")
    
    if new:
        report_lines.append(f"📋 NEW ROLES ({len(new)}):")
        for job in new:
            firm = job.get('firm', 'Unknown')
            title = job.get('title', 'Check URL')
            url = job.get('url', job.get('careers_url', ''))
            location = job.get('location', job.get('location_confirmed', ''))
            if url:
                report_lines.append(f"  • {firm}: {title} [{location}]")
                report_lines.append(f"    → {url}")
            else:
                report_lines.append(f"  • {firm}: {title} [{location}]")
        report_lines.append("")
    
    if events:
        report_lines.append(f"📅 EVENTS ({len(events)}):")
        for event in events:
            firm = event.get('firm', 'Unknown')
            detected = event.get('events_detected', [])
            url = event.get('url', '')
            report_lines.append(f"  • {firm}: {', '.join(detected[:3])}")
            if url:
                report_lines.append(f"    → {url}")
        report_lines.append("")
    
    if not new and not events:
        report_lines.append("No new roles or events detected today.")
    
    # Also list firms checked (summary)
    report_lines.append(f"✅ Scanned {len(FIRMS)} firms and {len(FIRMS_WITH_EVENTS)} event pages.")
    
    report = "\n".join(report_lines)
    
    # Print to console / GitHub Actions log
    print(f"\n{'='*60}")
    print(report)
    print(f"{'='*60}")
    
    # Save report to file
    report_filename = f"report_{datetime.now().strftime('%Y%m%d')}.txt"
    with open(report_filename, "w") as f:
        f.write(report)
    print(f"\nReport saved to {report_filename}")
    
    # Send Telegram notification (reads credentials from environment variables)
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    
    if bot_token and chat_id:
        # Telegram has a 4096 char limit per message
        if len(report) > 4000:
            # Split into chunks
            chunks = [report[i:i+4000] for i in range(0, len(report), 4000)]
            for chunk in chunks:
                send_telegram_notification(bot_token, chat_id, chunk)
        else:
            send_telegram_notification(bot_token, chat_id, report)
        print("Telegram notification sent.")
    else:
        print("Telegram not configured. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables.")
