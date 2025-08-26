import streamlit as st
import os
import openai
from datetime import datetime
import pandas as pd
import plotly.express as px
from typing import List, Dict, Any
import json
import re

# Configure Streamlit page
st.set_page_config(
    page_title="AI Bug Fix Assistant",
    page_icon="🐛",
    layout="wide",
    initial_sidebar_state="expanded"
)

class BugFixAssistant:
    def __init__(self):
        self.api_key = None
        self.client = None
        
    def initialize_openai(self, api_key: str) -> bool:
        """Initialize OpenAI client with the provided API key"""
        try:
            self.api_key = api_key
            self.client = openai.OpenAI(api_key=api_key)
            # Test the connection
            self.client.models.list()
            return True
        except Exception as e:
            st.error(f"Failed to initialize OpenAI: {str(e)}")
            return False
    
    def analyze_code(self, code: str, language: str, description: str = "") -> Dict[str, Any]:
        """Analyze code for bugs and suggest fixes"""
        if not self.client:
            return {"error": "OpenAI client not initialized"}
        
        prompt = f"""
        You are an expert code reviewer and bug fix specialist. Analyze the following {language} code for potential bugs, issues, and improvements.
        
        Code to analyze:
        ```{language}
        {code}
        ```
        
        Additional context: {description}
        
        Provide a comprehensive analysis in JSON format with the following structure:
        {{
            "bugs_found": [
                {{
                    "severity": "high|medium|low",
                    "type": "bug_type",
                    "line_numbers": [1, 2, 3],
                    "description": "detailed description",
                    "potential_impact": "impact description"
                }}
            ],
            "suggestions": [
                {{
                    "category": "performance|security|maintainability|readability",
                    "description": "improvement description",
                    "priority": "high|medium|low"
                }}
            ],
            "fixed_code": "complete fixed code here",
            "explanation": "detailed explanation of all changes made"
        }}
        
        Focus on:
        1. Security vulnerabilities
        2. Performance issues
        3. Logic errors
        4. Best practices violations
        5. Code maintainability
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert software engineer specializing in code analysis and bug fixing. Always respond with valid JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            
            result = response.choices[0].message.content
            # Extract JSON from the response
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {"error": "Could not parse AI response"}
                
        except Exception as e:
            return {"error": f"Analysis failed: {str(e)}"}
    
    def get_learning_resources(self, bug_types: List[str], language: str) -> List[Dict[str, str]]:
        """Generate learning resources based on found bugs"""
        if not self.client:
            return []
        
        prompt = f"""
        Based on the following bug types found in {language} code: {', '.join(bug_types)}
        
        Suggest 5 specific learning resources (articles, tutorials, documentation) that would help a developer understand and prevent these types of bugs. Format as JSON array:
        [
            {{
                "title": "resource title",
                "type": "article|tutorial|documentation|course",
                "description": "brief description",
                "relevance": "how it relates to the bugs found"
            }}
        ]
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful coding mentor. Always respond with valid JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            result = response.choices[0].message.content
            json_match = re.search(r'\[.*\]', result, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return []
                
        except Exception as e:
            st.error(f"Failed to get learning resources: {str(e)}")
            return []

def main():
    st.title("🐛 AI Bug Fix Assistant")
    st.markdown("""
    ### Intelligent Code Analysis & Bug Detection
    
    This tool uses advanced AI to analyze your code for bugs, security vulnerabilities, and optimization opportunities.
    Perfect for financial data processing, API development, and critical business logic validation.
    
    **Relevance to Financial Data Processing:**
    - Detect issues that could affect SEC filing data integrity
    - Identify security vulnerabilities in trading systems  
    - Optimize performance for large dataset processing
    - Ensure compliance with data handling regulations
    """)
    
    # Initialize the assistant
    if 'assistant' not in st.session_state:
        st.session_state.assistant = BugFixAssistant()
    
    # Sidebar for API key and settings
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            help="Enter your OpenAI API key to enable AI analysis"
        )
        
        if api_key and api_key != st.session_state.get('current_api_key'):
            if st.session_state.assistant.initialize_openai(api_key):
                st.session_state.current_api_key = api_key
                st.success("✅ OpenAI connected successfully!")
            else:
                st.error("❌ Failed to connect to OpenAI")
        
        # Language selection
        language = st.selectbox(
            "Programming Language",
            ["Python", "JavaScript", "Java", "C++", "C#", "Go", "Rust", "SQL", "Other"],
            help="Select the programming language of your code"
        )
        
        st.markdown("---")
        st.markdown("### 📊 Analysis History")
        if 'analysis_history' in st.session_state:
            st.metric("Total Analyses", len(st.session_state.analysis_history))
            if st.session_state.analysis_history:
                avg_bugs = sum(len(a.get('bugs_found', [])) for a in st.session_state.analysis_history) / len(st.session_state.analysis_history)
                st.metric("Avg Bugs Found", f"{avg_bugs:.1f}")
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Code Input")
        
        # Code input
        code_input = st.text_area(
            "Paste your code here:",
            height=400,
            placeholder="Enter your code here...\n\nExample:\ndef calculate_total(items):\n    total = 0\n    for item in items:\n        total += item.price\n    return total",
            help="Paste the code you want to analyze for bugs and improvements"
        )
        
        # Additional context
        description = st.text_area(
            "Additional Context (Optional):",
            height=100,
            placeholder="Describe what this code is supposed to do, any specific concerns, or context about its usage...",
            help="Provide context to help the AI better understand your code"
        )
        
        # Analysis button
        analyze_button = st.button(
            "🔍 Analyze Code",
            type="primary",
            disabled=not (api_key and code_input.strip()),
            help="Click to analyze your code for bugs and improvements"
        )
    
    with col2:
        st.header("🔧 Analysis Results")
        
        if analyze_button and code_input.strip():
            with st.spinner("🤖 AI is analyzing your code..."):
                analysis = st.session_state.assistant.analyze_code(
                    code_input, language.lower(), description
                )
                
                # Store in session state
                if 'analysis_history' not in st.session_state:
                    st.session_state.analysis_history = []
                
                analysis_record = {
                    'timestamp': datetime.now(),
                    'language': language,
                    'code_length': len(code_input),
                    **analysis
                }
                st.session_state.analysis_history.append(analysis_record)
                st.session_state.current_analysis = analysis
        
        # Display current analysis
        if 'current_analysis' in st.session_state:
            analysis = st.session_state.current_analysis
            
            if 'error' in analysis:
                st.error(f"❌ Analysis Error: {analysis['error']}")
            else:
                # Bugs found
                if 'bugs_found' in analysis and analysis['bugs_found']:
                    st.subheader("🐛 Bugs Found")
                    
                    for i, bug in enumerate(analysis['bugs_found']):
                        severity_color = {
                            'high': '🔴',
                            'medium': '🟡', 
                            'low': '🟢'
                        }.get(bug.get('severity', 'medium'), '🟡')
                        
                        with st.expander(f"{severity_color} {bug.get('type', 'Unknown')} (Severity: {bug.get('severity', 'medium').title()})"):
                            st.write(f"**Description:** {bug.get('description', 'No description')}")
                            if bug.get('line_numbers'):
                                st.write(f"**Line Numbers:** {', '.join(map(str, bug['line_numbers']))}")
                            st.write(f"**Potential Impact:** {bug.get('potential_impact', 'Unknown impact')}")
                else:
                    st.success("✅ No bugs found! Your code looks good.")
                
                # Suggestions
                if 'suggestions' in analysis and analysis['suggestions']:
                    st.subheader("💡 Improvement Suggestions")
                    
                    for suggestion in analysis['suggestions']:
                        priority_color = {
                            'high': '🔴',
                            'medium': '🟡',
                            'low': '🟢'
                        }.get(suggestion.get('priority', 'medium'), '🟡')
                        
                        st.info(f"{priority_color} **{suggestion.get('category', 'General').title()}**: {suggestion.get('description', 'No description')}")
    
    # Fixed code display
    if 'current_analysis' in st.session_state and 'fixed_code' in st.session_state.current_analysis:
        st.header("✨ Improved Code")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📋 Original Code")
            st.code(code_input, language=language.lower())
        
        with col2:
            st.subheader("🛠️ Fixed Code")
            fixed_code = st.session_state.current_analysis['fixed_code']
            st.code(fixed_code, language=language.lower())
            
            # Copy button
            st.download_button(
                label="💾 Download Fixed Code",
                data=fixed_code,
                file_name=f"fixed_code.{language.lower()}",
                mime="text/plain"
            )
        
        # Explanation
        if 'explanation' in st.session_state.current_analysis:
            st.subheader("📖 Explanation of Changes")
            st.markdown(st.session_state.current_analysis['explanation'])
    
    # Learning resources
    if 'current_analysis' in st.session_state and 'bugs_found' in st.session_state.current_analysis:
        bugs = st.session_state.current_analysis['bugs_found']
        if bugs:
            st.header("📚 Learning Resources")
            
            bug_types = [bug.get('type', 'unknown') for bug in bugs]
            
            with st.spinner("Finding relevant learning resources..."):
                resources = st.session_state.assistant.get_learning_resources(bug_types, language)
            
            if resources:
                for resource in resources[:5]:  # Limit to 5 resources
                    with st.expander(f"📖 {resource.get('title', 'Resource')}"):
                        st.write(f"**Type:** {resource.get('type', 'Unknown').title()}")
                        st.write(f"**Description:** {resource.get('description', 'No description')}")
                        st.write(f"**Relevance:** {resource.get('relevance', 'General programming improvement')}")
    
    # Analytics dashboard
    if 'analysis_history' in st.session_state and len(st.session_state.analysis_history) > 0:
        st.header("📈 Analytics Dashboard")
        
        history = st.session_state.analysis_history
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Bug severity distribution
            bug_severities = []
            for analysis in history:
                if 'bugs_found' in analysis:
                    bug_severities.extend([bug.get('severity', 'unknown') for bug in analysis['bugs_found']])
            
            if bug_severities:
                severity_df = pd.DataFrame(bug_severities, columns=['Severity'])
                severity_counts = severity_df['Severity'].value_counts()
                
                fig = px.pie(
                    values=severity_counts.values,
                    names=severity_counts.index,
                    title="Bug Severity Distribution",
                    color_discrete_map={'high': '#ff4444', 'medium': '#ffaa44', 'low': '#44ff44'}
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Languages analyzed
            languages = [a.get('language', 'Unknown') for a in history]
            lang_df = pd.DataFrame(languages, columns=['Language'])
            lang_counts = lang_df['Language'].value_counts()
            
            fig = px.bar(
                x=lang_counts.values,
                y=lang_counts.index,
                orientation='h',
                title="Languages Analyzed",
                labels={'x': 'Count', 'y': 'Language'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col3:
            # Analysis timeline
            timestamps = [a.get('timestamp', datetime.now()) for a in history]
            dates = [ts.date() for ts in timestamps]
            date_df = pd.DataFrame(dates, columns=['Date'])
            date_counts = date_df['Date'].value_counts().sort_index()
            
            fig = px.line(
                x=date_counts.index,
                y=date_counts.values,
                title="Analyses Over Time",
                labels={'x': 'Date', 'y': 'Number of Analyses'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🤖 AI Bug Fix Assistant - Powered by OpenAI GPT-4</p>
        <p>Perfect for financial data processing, API development, and critical business systems</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()