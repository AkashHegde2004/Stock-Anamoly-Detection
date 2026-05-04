"""
LLM-based Investment Insight Service
Uses Google Gemini API to generate natural language explanations and investment insights
"""

import google.generativeai as genai
import json
import os
import pandas as pd
from typing import Dict, List, Optional
import logging
from datetime import datetime
import requests
from groq import Groq

from env_bootstrap import load_app_environment
from schemas.stock_schemas import Anomaly, PredictionPoint, RiskMetrics, LLMInsightResponse

# Ensure .env is loaded even if this module is imported before main.py runs
load_app_environment()

logger = logging.getLogger(__name__)


def _clean_api_key(raw: Optional[str]) -> str:
    if not raw:
        return ""
    return raw.strip().lstrip("\ufeff").strip().strip('"').strip("'").strip()

class LLMExplainerService:
    """
    Service for generating natural language explanations using Google Gemini API
    
    Features:
    - Anomaly explanation and interpretation
    - Technical analysis insights
    - Risk assessment in plain language
    - Investment recommendations (educational only)
    - Structured JSON output for consistent UI integration
    """
    
    def __init__(self, gemini_api_key: Optional[str] = None, groq_api_key: Optional[str] = None):
        """
        Initialize LLM service with Gemini and Groq APIs
        
        Args:
            gemini_api_key: Google Gemini API key
            groq_api_key: Groq API key
        """
        # 1. Initialize Gemini
        self.gemini_api_key = _clean_api_key(gemini_api_key or os.getenv('GEMINI_API_KEY')) or None
        if not self.gemini_api_key:
            logger.warning("No Gemini API key provided. Gemini features will be disabled.")
            self.gemini_enabled = False
            self.model = None
        else:
            try:
                genai.configure(api_key=self.gemini_api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                self.gemini_enabled = True
                logger.info("Gemini API initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini API: {str(e)}")
                self.gemini_enabled = False
                self.model = None
        
        # 2. Initialize Groq
        self.groq_api_key = _clean_api_key(groq_api_key or os.getenv('GROQ_API_KEY')) or None
        if not self.groq_api_key:
            logger.warning("No Groq API key provided. Groq features will be disabled.")
            self.groq_enabled = False
            self.groq_client = None
        else:
            try:
                self.groq_client = Groq(api_key=self.groq_api_key)
                self.groq_enabled = True
                self._groq_init_error = None
                logger.info("Groq API initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Groq API: {str(e)}")
                self._groq_init_error = str(e)
                self.groq_enabled = False
                self.groq_client = None
        
        # Overall service status
        self.enabled = self.gemini_enabled or self.groq_enabled
        self._groq_init_error: Optional[str] = None

    def get_groq_diagnostics(self) -> Dict[str, object]:
        """For GET /api/risk/groq-status — no secrets returned."""
        load_app_environment()
        key = _clean_api_key(os.getenv("GROQ_API_KEY"))
        ready = self._ensure_groq() and self.groq_client is not None
        return {
            "groq_key_present": bool(key),
            "groq_key_length": len(key) if key else 0,
            "groq_client_ready": ready,
            "init_error": self._groq_init_error,
        }

    def _ensure_groq(self) -> bool:
        """
        Reload GROQ_API_KEY from the environment and create the client if missing.
        Fixes startup when .env was not on cwd or the key was added after the server started.
        """
        load_app_environment()
        key = _clean_api_key(os.getenv("GROQ_API_KEY"))
        if not key:
            self.groq_api_key = None
            self.groq_enabled = False
            self.groq_client = None
            self._groq_init_error = "GROQ_API_KEY is not set or could not be read from backend/.env"
            logger.warning(
                "GROQ_API_KEY is empty after load_app_environment(). "
                "Put GROQ_API_KEY=gsk_... in backend/.env (same folder as main.py), save as UTF-8, then restart the server."
            )
            return False
        if self.groq_client is not None and self.groq_api_key == key and self.groq_enabled:
            self._groq_init_error = None
            return True
        try:
            self.groq_api_key = key
            self.groq_client = Groq(api_key=key)
            self.groq_enabled = True
            self.enabled = self.gemini_enabled or self.groq_enabled
            self._groq_init_error = None
            logger.info("Groq client ready (lazy init)")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Groq API: {str(e)}")
            self._groq_init_error = str(e)
            self.groq_enabled = False
            self.groq_client = None
            return False
    
    async def generate_comprehensive_insights(
        self,
        ticker: str,
        anomalies: List[Anomaly],
        predictions: List[PredictionPoint],
        risk_metrics: RiskMetrics,
        technical_indicators: Dict[str, float],
        stock_info: Optional[Dict] = None
    ) -> Dict[str, str]:
        """
        Generate comprehensive investment insights using LLM
        
        Args:
            ticker: Stock ticker symbol
            anomalies: List of detected anomalies
            predictions: List of price predictions
            risk_metrics: RiskMetrics object
            technical_indicators: Dictionary of technical indicator values
            stock_info: Optional stock information
            
        Returns:
            Dictionary with structured insights
        """
        if not self.enabled:
            return self._generate_fallback_insights()
        
        try:
            # Convert RiskMetrics to dict if needed
            risk_dict = risk_metrics.__dict__ if hasattr(risk_metrics, '__dict__') else risk_metrics
            
            # Prepare context for LLM
            context = self._prepare_analysis_context(
                ticker, anomalies, predictions, risk_dict, technical_indicators, stock_info
            )
            
            # Generate insights using Gemini
            prompt = self._create_analysis_prompt(context)
            
            logger.info(f"Generating LLM insights for {ticker}")
            response = self.model.generate_content(prompt)
            
            # Parse structured response
            insights = self._parse_llm_response(response.text)
            
            logger.info(f"Successfully generated LLM insights for {ticker}")
            return insights
            
        except Exception as e:
            logger.error(f"Error generating LLM insights: {str(e)}")
            return self._generate_fallback_insights()
    
    def _prepare_analysis_context(
        self,
        ticker: str,
        anomalies: List[Anomaly],
        predictions: List[PredictionPoint],
        risk_metrics: Dict[str, float],
        technical_indicators: Dict[str, float],
        stock_info: Optional[Dict] = None
    ) -> Dict:
        """Prepare structured context for LLM analysis"""
        
        # Summarize anomalies
        anomaly_summary = {
            'total_count': len(anomalies),
            'types': {},
            'recent_anomalies': []
        }
        
        for anomaly in anomalies:
            anomaly_type = anomaly.anomaly_type.value
            anomaly_summary['types'][anomaly_type] = anomaly_summary['types'].get(anomaly_type, 0) + 1
            
            # Keep recent anomalies (last 5)
            if len(anomaly_summary['recent_anomalies']) < 5:
                anomaly_summary['recent_anomalies'].append({
                    'date': anomaly.date.strftime('%Y-%m-%d'),
                    'type': anomaly_type,
                    'severity': round(anomaly.severity_score, 3),
                    'description': anomaly.description
                })
        
        # Summarize predictions
        prediction_summary = {
            'horizon_days': len(predictions),
            'price_trend': 'neutral',
            'price_change_percent': 0.0,
            'predictions': []
        }
        
        if predictions:
            first_price = predictions[0].predicted_price
            last_price = predictions[-1].predicted_price
            price_change = ((last_price - first_price) / first_price) * 100
            
            prediction_summary['price_change_percent'] = round(price_change, 2)
            prediction_summary['price_trend'] = 'bullish' if price_change > 2 else 'bearish' if price_change < -2 else 'neutral'
            
            for pred in predictions[:5]:  # First 5 predictions
                prediction_summary['predictions'].append({
                    'date': pred.date.strftime('%Y-%m-%d'),
                    'price': round(pred.predicted_price, 2),
                    'confidence_lower': round(pred.confidence_lower, 2) if pred.confidence_lower else None,
                    'confidence_upper': round(pred.confidence_upper, 2) if pred.confidence_upper else None
                })
        
        # Key risk metrics
        key_risk_metrics = {
            'volatility': round(risk_metrics.get('volatility', 0) * 100, 2),
            'max_drawdown': round(risk_metrics.get('max_drawdown', 0) * 100, 2),
            'sharpe_ratio': round(risk_metrics.get('sharpe_ratio', 0), 2),
            'var_95': round(risk_metrics.get('var_95', 0) * 100, 2)
        }
        
        # Key technical indicators
        key_technical = {}
        for indicator, value in technical_indicators.items():
            if not pd.isna(value):
                key_technical[indicator] = round(float(value), 2)
        
        return {
            'ticker': ticker,
            'stock_info': stock_info or {},
            'anomalies': anomaly_summary,
            'predictions': prediction_summary,
            'risk_metrics': key_risk_metrics,
            'technical_indicators': key_technical,
            'analysis_date': datetime.now().strftime('%Y-%m-%d')
        }
    
    def _create_analysis_prompt(self, context: Dict) -> str:
        """Create structured prompt for LLM analysis"""
        
        prompt = f"""
You are an expert financial analyst providing investment insights for Indian stock market. 
Analyze the following data for {context['ticker']} and provide structured insights.

CONTEXT DATA:
{json.dumps(context, indent=2)}

ANALYSIS REQUIREMENTS:
1. Provide clear, beginner-friendly explanations
2. Focus on actionable insights
3. Include educational disclaimers
4. Use Indian market context
5. Respond in valid JSON format only

REQUIRED JSON OUTPUT FORMAT:
{{
    "anomaly_summary": "Brief explanation of detected anomalies and their significance (2-3 sentences)",
    "technical_trend": "Analysis of technical indicators and current trend (2-3 sentences)",
    "risk_analysis": "Risk assessment in plain language with key metrics explanation (2-3 sentences)",
    "future_outlook": "Price prediction interpretation and market outlook (2-3 sentences)",
    "investment_action": "Educational investment suggestion: Buy/Hold/Sell with reasoning (1-2 sentences)",
    "confidence_level": "High/Medium/Low confidence with brief justification"
}}

GUIDELINES:
- Keep each section concise but informative
- Use percentages and specific numbers from the data
- Explain technical terms in simple language
- Always include "This is for educational purposes only, not financial advice"
- Consider Indian market conditions and investor behavior
- Be objective and balanced in assessment

Provide only the JSON response, no additional text.
"""
        return prompt
    
    def _parse_llm_response(self, response_text: str) -> Dict[str, str]:
        """Parse LLM response and extract structured insights"""
        try:
            # Try to extract JSON from response
            response_text = response_text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.startswith('```'):
                response_text = response_text[3:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            # Parse JSON
            insights = json.loads(response_text)
            
            # Validate required fields
            required_fields = [
                'anomaly_summary', 'technical_trend', 'risk_analysis',
                'future_outlook', 'investment_action', 'confidence_level'
            ]
            
            for field in required_fields:
                if field not in insights:
                    insights[field] = f"Analysis for {field} not available"
            
            return insights
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM JSON response: {str(e)}")
            return self._generate_fallback_insights()
        except Exception as e:
            logger.error(f"Error parsing LLM response: {str(e)}")
            return self._generate_fallback_insights()
    
    def _generate_fallback_insights(self) -> Dict[str, str]:
        """Generate fallback insights when LLM fails"""
        return {
            'anomaly_summary': 'Anomaly analysis completed using statistical methods. Review detected patterns for potential trading opportunities.',
            'technical_trend': 'Technical indicators show mixed signals. Consider multiple timeframes for better trend confirmation.',
            'risk_analysis': 'Risk metrics calculated based on historical volatility. Monitor position sizing and stop-loss levels.',
            'future_outlook': 'Price predictions based on LSTM model. Market conditions may affect actual outcomes significantly.',
            'investment_action': 'Hold - Maintain current position while monitoring key support/resistance levels. This is for educational purposes only.',
            'confidence_level': 'Medium - Analysis based on available data but market conditions can change rapidly.'
        }
    
    def _generate_fallback_response(self, ticker: str, error: Optional[str] = None) -> LLMInsightResponse:
        """Generate fallback response when LLM is not available"""
        insights = self._generate_fallback_insights()
        
        if error:
            insights['anomaly_summary'] = f"LLM analysis unavailable ({error}). Using statistical analysis results."
        
        return LLMInsightResponse(
            anomaly_summary=insights['anomaly_summary'],
            technical_trend=insights['technical_trend'],
            risk_analysis=insights['risk_analysis'],
            future_outlook=insights['future_outlook'],
            investment_action=insights['investment_action'],
            confidence_level=insights['confidence_level'],
            timestamp=datetime.now()
        )
    
    def explain_anomaly(self, anomaly: Anomaly, context: Dict) -> str:
        """
        Generate detailed explanation for a specific anomaly
        
        Args:
            anomaly: Anomaly object to explain
            context: Additional context (stock info, market conditions)
            
        Returns:
            Natural language explanation of the anomaly
        """
        if not self.enabled:
            return f"Anomaly detected on {anomaly.date.strftime('%Y-%m-%d')}: {anomaly.description}"
        
        try:
            prompt = f"""
Explain this stock market anomaly in simple terms for a beginner investor:

Anomaly Details:
- Date: {anomaly.date.strftime('%Y-%m-%d')}
- Type: {anomaly.anomaly_type.value}
- Severity: {anomaly.severity_score:.2f}
- Description: {anomaly.description}
- Supporting Data: {json.dumps(anomaly.supporting_indicators, indent=2)}

Context: {json.dumps(context, indent=2)}

Provide a 2-3 sentence explanation covering:
1. What happened
2. Why it might be significant
3. What investors should consider

Keep it educational and beginner-friendly.
"""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error explaining anomaly: {str(e)}")
            return f"Anomaly detected on {anomaly.date.strftime('%Y-%m-%d')}: {anomaly.description}"
    
    def get_market_sentiment_analysis(
        self, 
        ticker: str, 
        recent_data: Dict
    ) -> str:
        """
        Generate market sentiment analysis
        
        Args:
            ticker: Stock ticker
            recent_data: Recent market data and indicators
            
        Returns:
            Market sentiment analysis text
        """
        if not self.enabled:
            return "Market sentiment analysis requires LLM service to be enabled."
        
        try:
            prompt = f"""
Analyze the market sentiment for {ticker} based on recent data:

{json.dumps(recent_data, indent=2)}

Provide a brief market sentiment analysis (2-3 sentences) covering:
1. Overall market mood (bullish/bearish/neutral)
2. Key factors influencing sentiment
3. Short-term outlook

Keep it concise and actionable for Indian stock market investors.
"""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error generating sentiment analysis: {str(e)}")
            return "Unable to generate sentiment analysis at this time."
    
    async def explain_anomaly(
        self, 
        ticker: str, 
        anomaly: Anomaly, 
        context_data: Dict = None
    ) -> str:
        """Explain a specific anomaly"""
        return self.explain_anomaly(anomaly, context_data or {})
    
    async def generate_market_summary(
        self, 
        ticker: str, 
        recent_performance: Dict, 
        market_context: Dict = None
    ) -> str:
        """Generate market summary"""
        return self.get_market_sentiment_analysis(ticker, recent_performance)
    
    async def explain_risk_metrics(
        self, 
        ticker: str, 
        risk_metrics: RiskMetrics, 
        comparison_data: Dict = None
    ) -> str:
        """Explain risk metrics in simple terms"""
        if not self.enabled:
            return "Risk metrics explanation requires LLM service to be enabled."
        
        try:
            risk_dict = risk_metrics.__dict__ if hasattr(risk_metrics, '__dict__') else risk_metrics
            
            prompt = f"""
Explain these risk metrics for {ticker} in beginner-friendly terms:

Risk Metrics:
{json.dumps(risk_dict, indent=2)}

Comparison Data:
{json.dumps(comparison_data or {}, indent=2)}

Provide a clear explanation (3-4 sentences) covering:
1. What these numbers mean for an investor
2. Whether the risk level is high, medium, or low
3. What actions an investor might consider

Use simple language and avoid jargon.
"""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error explaining risk metrics: {str(e)}")
            return "Unable to explain risk metrics at this time."

    def _groq_model_candidates(self) -> List[str]:
        env_model = (os.getenv("GROQ_MODEL") or "").strip()
        defaults = [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "llama-3.1-70b-versatile",
            "mixtral-8x7b-32768",
        ]
        out: List[str] = []
        if env_model:
            out.append(env_model)
        for m in defaults:
            if m and m not in out:
                out.append(m)
        return out

    @staticmethod
    def _strip_json_fences(text: str) -> str:
        t = (text or "").strip()
        if t.startswith("```"):
            lines = t.split("\n")
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip().startswith("```"):
                lines = lines[:-1]
            t = "\n".join(lines).strip()
        return t

    def generate_groq_risk_report(self, ticker: str, risk_metrics: Dict, risk_interpretation: Dict = None) -> Dict[str, str]:
        """
        Generate a detailed and highly structured risk analysis report using Groq API library.
        """
        if not self._ensure_groq() or not self.groq_client:
            err = self._groq_init_error or "Unknown error"
            return {
                "executive_summary": (
                    "Groq could not be used. The API reads GROQ_API_KEY from backend/.env next to main.py. "
                    "Restart the backend after saving. If you use two terminals, confirm the React app proxies to this same Python process (package.json proxy → http://localhost:8000)."
                ),
                "market_implications": "Service unavailable.",
                "technical_perspective": "Data unavailable.",
                "drawdown_analysis": "Data unavailable.",
                "strategic_recommendation": (
                    f"Diagnostic detail: {err}. Open GET /api/risk/groq-status in the browser or Swagger /docs for a live check."
                ),
            }

        volatility = (risk_metrics.get('volatility') or 0) * 100
        max_drawdown = (risk_metrics.get('max_drawdown') or 0) * 100
        sharpe_ratio = risk_metrics.get('sharpe_ratio') or 0
        var_95 = (risk_metrics.get('var_95') or 0) * 100
        sortino_ratio = risk_metrics.get('sortino_ratio') or 0
        cvar_95 = (risk_metrics.get('cvar_95') or 0) * 100
        downside_dev = (risk_metrics.get('downside_deviation') or 0) * 100
        interpretation_block = json.dumps(risk_interpretation or {}, indent=2)

        prompt = f"""You are writing for a retail investor researching {ticker}.

Quantitative risk metrics (decimals already scaled to human-readable percentages where noted):
- Annualized volatility: {volatility:.2f}%
- Maximum drawdown: {max_drawdown:.2f}%
- Sharpe ratio: {sharpe_ratio:.3f}
- Value at Risk (95%, 1-day loss magnitude as % of capital at risk): {var_95:.2f}%
- Conditional VaR / CVaR (95%): {cvar_95:.2f}%
- Sortino ratio: {sortino_ratio:.3f}
- Downside deviation: {downside_dev:.2f}%

System / rule-based interpretation (use as factual anchors; expand and explain, do not contradict without justification):
{interpretation_block}

Return ONE JSON object with exactly these 5 keys. Each value must be a single string containing rich prose (no bullet lists inside strings):
- executive_summary: 6–8 sentences. Overall risk posture, time horizon sensitivity, and how metrics fit together.
- market_implications: 6–8 sentences. Benchmark against typical NSE large-cap / global peers where relevant, regime (risk-on/off) considerations, liquidity/volatility trade-offs.
- technical_perspective: 6–8 sentences. Volatility clustering, VaR/CVaR for position sizing and stop placement, how Sharpe/Sortino inform reward-for-risk.
- drawdown_analysis: 5–7 sentences. Worst peak-to-trough context, recovery mindset, tail-risk awareness, diversification caveats.
- strategic_recommendation: 6–8 sentences. Scenario-based guidance (bull/base/bear), monitoring checklist, educational only — no guaranteed outcomes.

Use clear professional English. Do not include markdown fences or commentary outside the JSON."""

        system_msg = (
            "You are an expert financial risk analyst for global and Indian equities. "
            "Reply with a single valid JSON object only. Keys must be exactly: "
            "executive_summary, market_implications, technical_perspective, drawdown_analysis, strategic_recommendation."
        )

        last_error = None
        for model in self._groq_model_candidates():
            for use_json_mode in (True, False):
                try:
                    kwargs = {
                        "model": model,
                        "messages": [
                            {"role": "system", "content": system_msg},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.35,
                        "max_tokens": 4096,
                    }
                    if use_json_mode:
                        kwargs["response_format"] = {"type": "json_object"}

                    logger.info(f"Generating Groq risk report for {ticker} model={model} json_mode={use_json_mode}")
                    completion = self.groq_client.chat.completions.create(**kwargs)
                    raw = completion.choices[0].message.content or ""
                    content = self._strip_json_fences(raw.strip())

                    start = content.find("{")
                    end = content.rfind("}") + 1
                    if start != -1 and end > start:
                        parsed = json.loads(content[start:end])
                    else:
                        parsed = json.loads(content)

                    required = [
                        "executive_summary",
                        "market_implications",
                        "technical_perspective",
                        "drawdown_analysis",
                        "strategic_recommendation",
                    ]
                    for key in required:
                        if key not in parsed or not str(parsed.get(key, "")).strip():
                            parsed[key] = "Analysis incomplete for this section; please retry."
                    return {k: str(parsed[k]) for k in required}

                except Exception as e:
                    last_error = e
                    logger.warning(
                        f"Groq risk report attempt failed model={model} json_mode={use_json_mode}: {str(e)}"
                    )
                    continue

        logger.error(f"Error generating Groq risk report after all retries: {str(last_error)}")
        return {
            "executive_summary": f"Groq API error after retries: {str(last_error)}",
            "market_implications": "Analysis failed — common causes: invalid or expired API key, model not available on your Groq tier, or network issues.",
            "technical_perspective": "Verify GROQ_API_KEY in backend/.env, optionally set GROQ_MODEL, upgrade the groq package (pip install -U 'groq>=1'), and restart uvicorn.",
            "drawdown_analysis": "Review quantitative metrics above while LLM service is unavailable.",
            "strategic_recommendation": "Educational use only — consult a licensed advisor for personal decisions.",
        }
    
    def generate_risk_insights(
        self, 
        ticker: str, 
        risk_metrics: Dict,
        risk_interpretation: Dict = None
    ) -> Dict[str, str]:
        """
        Generate comprehensive risk insights for the risk analysis page
        """
        if not self.enabled:
            return self._generate_fallback_risk_insights()
        
        try:
            # Extract key metrics
            volatility = risk_metrics.get('volatility', 0) * 100
            max_drawdown = risk_metrics.get('max_drawdown', 0) * 100
            sharpe_ratio = risk_metrics.get('sharpe_ratio', 0)
            var_95 = risk_metrics.get('var_95', 0) * 100
            sortino_ratio = risk_metrics.get('sortino_ratio', 0)
            
            prompt = f"""
            As a financial analyst, provide comprehensive risk insights for {ticker} based on these metrics:
            
            Risk Metrics:
            - Annualized Volatility: {volatility:.2f}%
            - Maximum Drawdown: {max_drawdown:.2f}%
            - Sharpe Ratio: {sharpe_ratio:.3f}
            - Value at Risk (95%): {var_95:.2f}%
            - Sortino Ratio: {sortino_ratio:.3f}
            
            Provide insights in this JSON format:
            {{
                "risk_analysis": "Detailed risk assessment and what these metrics mean",
                "future_outlook": "Investment outlook and potential scenarios",
                "investment_action": "BUY/HOLD/SELL recommendation",
                "anomaly_summary": "Key risk factors and considerations",
                "confidence_level": 85
            }}
            
            Make the analysis professional but accessible to retail investors.
            """
            
            response = self.model.generate_content(prompt)
            return self._parse_risk_insights_response(response.text)
            
        except Exception as e:
            logger.error(f"Error generating risk insights: {str(e)}")
            return self._generate_fallback_risk_insights()

    def _parse_risk_insights_response(self, response_text: str) -> Dict[str, str]:
        """Parse LLM response for risk insights"""
        try:
            # Try to extract JSON from response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response_text[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Fallback parsing
                return {
                    "risk_analysis": response_text[:200] + "..." if len(response_text) > 200 else response_text,
                    "future_outlook": "Market conditions suggest careful monitoring of this position.",
                    "investment_action": "HOLD",
                    "anomaly_summary": "Consider your risk tolerance before making investment decisions.",
                    "confidence_level": 75
                }
                
        except Exception as e:
            logger.error(f"Error parsing risk insights response: {str(e)}")
            return self._generate_fallback_risk_insights()

    def _generate_fallback_risk_insights(self) -> Dict[str, str]:
        """Generate fallback risk insights when LLM fails"""
        return {
            "risk_analysis": "Risk analysis is currently unavailable. Please review the quantitative metrics above for investment guidance.",
            "future_outlook": "Market conditions are subject to change. Consider consulting with a financial advisor for personalized advice.",
            "investment_action": "HOLD",
            "anomaly_summary": "Monitor market conditions and company fundamentals before making investment decisions.",
            "confidence_level": 50
        }
    
    async def analyze_predictions(
        self, 
        ticker: str, 
        predictions: List[PredictionPoint], 
        historical_accuracy: Dict = None
    ) -> str:
        """Analyze and explain predictions"""
        if not self.enabled:
            return "Prediction analysis requires LLM service to be enabled."
        
        try:
            pred_data = []
            for pred in predictions[:5]:  # First 5 predictions
                pred_data.append({
                    'date': pred.date.strftime('%Y-%m-%d'),
                    'price': round(pred.predicted_price, 2),
                    'confidence_lower': round(pred.confidence_lower, 2) if pred.confidence_lower else None,
                    'confidence_upper': round(pred.confidence_upper, 2) if pred.confidence_upper else None
                })
            
            prompt = f"""
Analyze these price predictions for {ticker}:

Predictions:
{json.dumps(pred_data, indent=2)}

Historical Accuracy:
{json.dumps(historical_accuracy or {}, indent=2)}

Provide analysis (2-3 sentences) covering:
1. Overall price trend direction
2. Confidence level in predictions
3. Key factors investors should watch

Keep it practical and actionable.
"""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error analyzing predictions: {str(e)}")
            return "Unable to analyze predictions at this time."
    
    def get_service_status(self) -> Dict[str, any]:
        """Get service status"""
        self._ensure_groq()
        return {
            'enabled': self.enabled,
            'gemini_enabled': self.gemini_enabled,
            'groq_enabled': self.groq_enabled,
            'gemini_configured': bool(self.gemini_api_key),
            'groq_configured': bool(_clean_api_key(os.getenv("GROQ_API_KEY") or self.groq_api_key)),
            'gemini_model': 'gemini-pro' if self.gemini_enabled else None,
            'groq_model': (os.getenv('GROQ_MODEL') or 'llama-3.3-70b-versatile') if self.groq_enabled else None,
            'last_check': datetime.now().isoformat()
        }
    
    def configure_service(
        self, 
        api_key: str, 
        model_name: str = "gemini-pro", 
        temperature: float = 0.3, 
        max_tokens: int = 1000
    ) -> bool:
        """Configure the LLM service"""
        try:
            self.api_key = api_key
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
            self.enabled = True
            logger.info("LLM service reconfigured successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to configure LLM service: {str(e)}")
            self.enabled = False
            return False
    
    def get_usage_stats(self) -> Dict[str, any]:
        """Get usage statistics"""
        return {
            'service_enabled': self.enabled,
            'total_requests': 0,  # Would need to implement tracking
            'successful_requests': 0,
            'failed_requests': 0,
            'last_request': None
        }