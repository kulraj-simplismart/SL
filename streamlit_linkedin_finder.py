#!/usr/bin/env python3
"""
Streamlit LinkedIn Finder App
Upload CSV files and find LinkedIn profiles using Serp API and Azure OpenAI
"""

import streamlit as st
import pandas as pd
import os
import time
import json
import requests
from typing import Dict, List, Any, Optional
import re
from urllib.parse import quote_plus
import io

from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

# Configuration
AZURE_OPENAI_API_KEY = ""
AZURE_OPENAI_ENDPOINT = "https://jaggery-open-ai.openai.azure.com/"
AZURE_OPENAI_DEPLOYMENT_NAME = "gpt-4o"
SERP_API_KEY = "142490775b89ee2aef36dfeb5aacdba66c3271b06fd51d36da351bd53996f814"

class LinkedInFinderAgent:
    """Agent for finding LinkedIn profiles using Serp API and Azure OpenAI"""
    
    def __init__(self, serp_api_key: str = None, azure_api_key: str = None, 
                 azure_endpoint: str = None, azure_deployment: str = None, 
                 openai_key: str = None):
        
        # Determine which LLM to use
        if openai_key:
            # Use OpenAI
            from langchain_openai import ChatOpenAI
            self.llm = ChatOpenAI(
                api_key=openai_key,
                model="gpt-4o",
                temperature=0.7
            )
        else:
            # Use Azure OpenAI
            azure_key = azure_api_key or AZURE_OPENAI_API_KEY
            azure_endpoint_url = azure_endpoint or AZURE_OPENAI_ENDPOINT
            azure_deployment_name = azure_deployment or AZURE_OPENAI_DEPLOYMENT_NAME
            
            self.llm = AzureChatOpenAI(
                azure_deployment=azure_deployment_name,
                openai_api_version="2024-02-15-preview",
                azure_endpoint=azure_endpoint_url,
                api_key=azure_key,
                temperature=0.7
            )
        
        self.serp_api_key = serp_api_key or SERP_API_KEY
    
    def search_linkedin_profiles(self, df: pd.DataFrame) -> pd.DataFrame:
        """Search for LinkedIn profiles for each person in the dataframe"""
        results = []
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for idx, row in df.iterrows():
            name = row['Name'] if 'Name' in row else row.iloc[0]
            title = row['Title'] if 'Title' in row else row.iloc[1] if len(row) > 1 else ""
            company = row['Company'] if 'Company' in row else row.iloc[2] if len(row) > 2 else ""
            
            status_text.text(f"Searching for {name} at {company}...")
            
            try:
                linkedin_url = self._find_linkedin_profile(name, title, company)
                search_method = "Serp API"
                notes = "Profile found via Serp API search"
                
            except Exception as e:
                linkedin_url = "Not found"
                search_method = "Failed"
                notes = f"Error: {str(e)}"
            
            results.append({
                'Name': name,
                'Title': title,
                'Company': company,
                'LinkedIn_URL': linkedin_url,
                'Search_Method': search_method,
                'Notes': notes
            })
            
            # Update progress
            progress = (idx + 1) / len(df)
            progress_bar.progress(progress)
            time.sleep(1)  # Rate limiting
        
        status_text.text("Search completed!")
        return pd.DataFrame(results)
    
    def _find_linkedin_profile(self, name: str, title: str, company: str) -> str:
        """Find LinkedIn profile using Serp API and Azure OpenAI"""
        
        # Generate search queries using Azure OpenAI
        search_queries = self._generate_search_queries(name, title, company)
        
        # Try each search query with Serp API
        for query in search_queries:
            try:
                linkedin_url = self._search_serp_api(query)
                if linkedin_url:
                    return linkedin_url
            except Exception as e:
                st.warning(f"Search query failed: {query} - {str(e)}")
                continue
        
        return "Not found"
    
    def _generate_search_queries(self, name: str, title: str, company: str) -> List[str]:
        """Generate search queries using Azure OpenAI"""
        
        prompt = f"""
        Generate 3 effective Google search queries to find the LinkedIn profile of {name}.
        
        Person Details:
        - Name: {name}
        - Title: {title}
        - Company: {company}
        
        Generate search queries that will help find their LinkedIn profile. Focus on:
        1. Name + Company + LinkedIn
        2. Name + Title + LinkedIn
        3. Name + Company + site:linkedin.com
        
        Return only the search queries, one per line, without numbering or explanations.
        """
        
        try:
            response = self.llm.invoke(prompt)
            queries = [q.strip() for q in response.content.split('\n') if q.strip()]
            
            # Add some fallback queries
            fallback_queries = [
                f'"{name}" "{company}" site:linkedin.com/in/',
                f'"{name}" "{title}" site:linkedin.com/in/',
                f'"{name}" "{company}" LinkedIn'
            ]
            
            return queries + fallback_queries
            
        except Exception as e:
            st.error(f"Error generating search queries: {str(e)}")
            # Return fallback queries
            return [
                f'"{name}" "{company}" site:linkedin.com/in/',
                f'"{name}" "{title}" site:linkedin.com/in/',
                f'"{name}" "{company}" LinkedIn'
            ]
    
    def _search_serp_api(self, query: str) -> Optional[str]:
        """Search using Serp API"""
        
        url = "https://serpapi.com/search"
        params = {
            "q": query,
            "api_key": self.serp_api_key,
            "engine": "google",
            "num": 10
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract LinkedIn URLs from search results
            if 'organic_results' in data:
                for result in data['organic_results']:
                    url = result.get('link', '')
                    if self._is_linkedin_profile_url(url):
                        return url
            
            return None
            
        except Exception as e:
            st.error(f"Serp API error: {str(e)}")
            return None
    
    def _is_linkedin_profile_url(self, url: str) -> bool:
        """Check if URL is a LinkedIn profile URL"""
        if not url:
            return False
        
        # LinkedIn profile patterns
        linkedin_patterns = [
            r'https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9\-_]+/?$',
            r'https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9\-_]+/.*$'
        ]
        
        for pattern in linkedin_patterns:
            if re.match(pattern, url):
                return True
        
        return False

def main():
    """Main Streamlit app"""
    
    st.set_page_config(
        page_title="LinkedIn Profile Finder",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 LinkedIn Profile Finder")
    st.markdown("Upload a CSV file with names, titles, and companies to find LinkedIn profiles")
    
    # Sidebar for configuration
    st.sidebar.header("Configuration")
    
    # Azure OpenAI Key input
    st.sidebar.subheader("🔑 Azure OpenAI Key")
    custom_azure_key = st.sidebar.text_input(
        "Enter your Azure OpenAI API Key",
        value=AZURE_OPENAI_API_KEY,
        type="password",
        help="Enter your Azure OpenAI API key. Leave empty to use the default key."
    )
    
    # Azure OpenAI Endpoint input
    custom_azure_endpoint = st.sidebar.text_input(
        "Enter your Azure OpenAI Endpoint",
        value=AZURE_OPENAI_ENDPOINT,
        help="Enter your Azure OpenAI endpoint URL."
    )
    
    # Azure OpenAI Deployment input
    custom_azure_deployment = st.sidebar.text_input(
        "Enter your Azure OpenAI Deployment Name",
        value=AZURE_OPENAI_DEPLOYMENT_NAME,
        help="Enter your Azure OpenAI deployment name."
    )
    
    # OpenAI Key input
    st.sidebar.subheader("🔑 OpenAI Key")
    custom_openai_key = st.sidebar.text_input(
        "Enter your OpenAI API Key",
        type="password",
        help="Enter your OpenAI API key if you want to use OpenAI instead of Azure OpenAI."
    )
    
    # Serp API Key input
    st.sidebar.subheader("🔑 Serp API Key")
    custom_serp_key = st.sidebar.text_input(
        "Enter your Serp API Key",
        value=SERP_API_KEY,
        type="password",
        help="Enter your Serp API key. Leave empty to use the default key."
    )
    
    # Use custom keys if provided, otherwise use defaults
    azure_api_key_to_use = custom_azure_key if custom_azure_key else AZURE_OPENAI_API_KEY
    azure_endpoint_to_use = custom_azure_endpoint if custom_azure_endpoint else AZURE_OPENAI_ENDPOINT
    azure_deployment_to_use = custom_azure_deployment if custom_azure_deployment else AZURE_OPENAI_DEPLOYMENT_NAME
    serp_api_key_to_use = custom_serp_key if custom_serp_key and custom_serp_key != SERP_API_KEY else SERP_API_KEY
    
    # Status indicators
    if azure_api_key_to_use:
        st.sidebar.success("✅ Azure OpenAI configured")
    else:
        st.sidebar.error("❌ Azure OpenAI key required")
        
    if custom_openai_key:
        st.sidebar.success("✅ OpenAI configured")
    
    if serp_api_key_to_use:
        st.sidebar.success("✅ Serp API configured")
    else:
        st.sidebar.error("❌ Serp API key required")
    
    # File upload
    st.header("📁 Upload CSV File")
    
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=['csv'],
        help="CSV should have columns: Name, Title, Company (or first 3 columns will be used)"
    )
    
    if uploaded_file is not None:
        try:
            # Read CSV
            df = pd.read_csv(uploaded_file)
            
            st.success(f"✅ File uploaded successfully!")
            st.write(f"**Rows:** {len(df)}")
            st.write(f"**Columns:** {list(df.columns)}")
            
            # Show preview
            st.subheader("📋 Data Preview")
            st.dataframe(df.head(), use_container_width=True)
            
            # Search button
            if st.button("🔍 Find LinkedIn Profiles", type="primary"):
                with st.spinner("Searching for LinkedIn profiles..."):
                    # Initialize agent with custom keys
                    agent = LinkedInFinderAgent(
                        serp_api_key=serp_api_key_to_use,
                        azure_api_key=azure_api_key_to_use,
                        azure_endpoint=azure_endpoint_to_use,
                        azure_deployment=azure_deployment_to_use,
                        openai_key=custom_openai_key
                    )
                    
                    # Search for profiles
                    results_df = agent.search_linkedin_profiles(df)
                    
                    # Display results
                    st.subheader("🎯 Search Results")
                    
                    # Count found profiles
                    found_count = len([url for url in results_df['LinkedIn_URL'] 
                                     if url not in ['Not found', 'Failed']])
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Profiles", len(results_df))
                    with col2:
                        st.metric("Found", found_count)
                    with col3:
                        st.metric("Success Rate", f"{(found_count/len(results_df)*100):.1f}%")
                    
                    # Show results table
                    st.dataframe(results_df, use_container_width=True)
                    
                    # Download button
                    st.subheader("📥 Download Results")
                    
                    # Convert to CSV
                    csv_buffer = io.StringIO()
                    results_df.to_csv(csv_buffer, index=False)
                    csv_data = csv_buffer.getvalue()
                    
                    st.download_button(
                        label="📄 Download CSV",
                        data=csv_data,
                        file_name="linkedin_profiles_found.csv",
                        mime="text/csv"
                    )
                    
                    # Show found profiles
                    if found_count > 0:
                        st.subheader("✅ Found Profiles")
                        found_profiles = results_df[results_df['LinkedIn_URL'] != 'Not found']
                        
                        for _, row in found_profiles.iterrows():
                            with st.expander(f"👤 {row['Name']} - {row['Company']}"):
                                st.write(f"**Title:** {row['Title']}")
                                st.write(f"**LinkedIn:** [{row['LinkedIn_URL']}]({row['LinkedIn_URL']})")
                                st.write(f"**Method:** {row['Search_Method']}")
                                st.write(f"**Notes:** {row['Notes']}")
                    
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
    
    # Instructions
    st.header("📖 Instructions")
    
    st.markdown("""
    ### How to use:
    1. **Prepare your CSV file** with columns: Name, Title, Company
    2. **Upload the file** using the file uploader above
    3. **Click "Find LinkedIn Profiles"** to start the search
    4. **Download the results** as a CSV file
    
    ### CSV Format:
    ```csv
    Name,Title,Company
    John Doe,Data Scientist,Google
    Jane Smith,Software Engineer,Microsoft
    ```
    
    ### Features:
    - 🔍 **Multiple search strategies** using Azure OpenAI
    - 🌐 **Serp API integration** for reliable search results
    - 📊 **Progress tracking** and real-time updates
    - 📥 **CSV export** with all results
    - ✅ **Success rate metrics**
    """)
    
    # Footer
    st.markdown("---")
    st.markdown("Built with Streamlit, Serp API, and Azure OpenAI")

if __name__ == "__main__":
    main() 