# LinkedIn Profile Search Agent

A LangGraph and LangChain-based agent that processes Excel files and generates intelligent LinkedIn search strategies using Azure OpenAI.

## Features

- 📊 **Excel/CSV Support**: Process both Excel (.xlsx) and CSV files
- 🤖 **LangGraph Workflow**: Structured agent workflow with state management
- 📈 **AI-Powered Search Strategies**: Generate optimized LinkedIn search queries
- ☁️ **Azure OpenAI Integration**: Uses Azure OpenAI for enhanced AI capabilities
- 🎯 **Smart Data Extraction**: Automatically detect name, title, and company columns
- 📝 **Detailed Logging**: Track search strategies and results
- 🔍 **Multiple Search Queries**: Generate primary and alternative search queries

## Setup

### 1. Install Dependencies

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 2. Configure Azure OpenAI

Set your Azure OpenAI credentials as environment variables:

```bash
export AZURE_OPENAI_API_KEY="your-azure-openai-api-key"
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com/"
export AZURE_OPENAI_DEPLOYMENT_NAME="your-deployment-name"
```

**Azure OpenAI Setup Steps:**
1. Create an Azure OpenAI resource in the Azure portal
2. Deploy a model (e.g., GPT-4o-mini) in your resource
3. Get your API key from the "Keys and Endpoint" section
4. Note your endpoint URL and deployment name

### 3. Prepare Your Data

Your Excel/CSV file should have columns for:
- **Name**: Full name of the person
- **Title**: Job title/position
- **Company**: Company/organization name

Example format:
```
Name,Title,Company
John Doe,Data Scientist,Google
Jane Smith,Product Manager,Microsoft
```

## Usage

### Basic Usage

```python
from linkedin_agent import LinkedInSearchAgent

# Create agent instance
agent = LinkedInSearchAgent()

# Run the agent
result = agent.run("your_data.xlsx")

# Check results
if result["success"]:
    print(f"Generated {result['generated_queries']} search queries")
    print(f"Output saved to: {result['output_file']}")
```

### Command Line Usage

```bash
# Create sample data (if needed)
python create_sample_data.py

# Run the agent
python linkedin_agent.py
```

## Workflow

The agent follows this LangGraph workflow:

1. **Load Data**: Read Excel/CSV file
2. **Analyze Data**: Normalize and clean data
3. **Generate Search Strategies**: Use Azure OpenAI to create optimized search queries
4. **Validate Results**: Clean up and validate search queries
5. **Save Results**: Export to Excel with search strategies

## Search Strategy Generation

The agent uses Azure OpenAI to generate intelligent LinkedIn search strategies:

### Primary Search Query
- Optimized query for finding the person's LinkedIn profile
- Uses name, title, and company information
- Formatted for search engines

### Alternative Queries
- Backup search strategies with different combinations
- Handles variations in name, title, or company
- Provides multiple search options

### Confidence Scoring
- AI-generated confidence score (0-1) for finding the person
- Based on data quality and search strategy effectiveness

## Output Format

The agent creates an Excel file with these additional columns:

- **linkedin_search_query**: Primary search query for LinkedIn
- **alternative_queries**: List of alternative search queries
- **confidence_score**: AI-generated confidence score (0-1)
- **search_method**: Method used (ai_generated)
- **notes**: Additional information about the search strategy

## Example Output

```
Name,Title,Company,linkedin_search_query,confidence_score,search_method,notes
John Doe,Data Scientist,Google,"John Doe" "Google" site:linkedin.com/in/,0.8,ai_generated,Generated search queries for manual LinkedIn search
Jane Smith,Product Manager,Microsoft,"Jane Smith" "Microsoft" site:linkedin.com/in/,0.7,ai_generated,Generated search queries for manual LinkedIn search
```

## Configuration

### API Keys
- `AZURE_OPENAI_API_KEY`: Required for Azure OpenAI functionality
- `AZURE_OPENAI_ENDPOINT`: Your Azure OpenAI endpoint URL
- `AZURE_OPENAI_DEPLOYMENT_NAME`: Your deployed model name

### Rate Limiting
- Azure OpenAI: 0.5 second delay between API calls
- Adjustable in the `generate_search_strategies` method

## Error Handling

The agent handles various error scenarios:
- Missing or invalid API keys
- Network connection issues
- Invalid file formats
- Empty or malformed data
- API rate limits

## Extending the Agent

### Adding New Search Methods

1. Create a new search method in `LinkedInSearchAgent`
2. Add it to the workflow
3. Implement the search logic

Example:
```python
def _custom_search_method(self, name: str, title: str, company: str) -> Dict[str, Any]:
    # Your custom search logic here
    return {
        'primary_query': 'your_search_query',
        'alternative_queries': ['backup_query1', 'backup_query2'],
        'confidence': 0.8,
        'notes': 'Custom search method'
    }
```

### Custom Data Processing

Modify the `analyze_data` method to handle custom data formats or add new validation rules.

## Troubleshooting

### Common Issues

1. **"No module named 'langchain'"**
   - Install requirements: `pip install -r requirements.txt`

2. **"Azure OpenAI API key not found"**
   - Set environment variables: `export AZURE_OPENAI_API_KEY="your-key"`

3. **"File not found"**
   - Ensure input file exists in the correct directory
   - Check file permissions

4. **"Azure OpenAI deployment not found"**
   - Verify your deployment name is correct
   - Check that the model is deployed in your Azure resource

### Debug Mode

Add debug logging by modifying the print statements in the agent methods.

## Azure OpenAI Benefits

Using Azure OpenAI provides several advantages:
- **Enterprise Security**: Data stays within Azure's secure infrastructure
- **Regional Compliance**: Choose deployment regions for data residency
- **Cost Management**: Better control over usage and costs
- **Integration**: Seamless integration with other Azure services
- **Custom Models**: Ability to fine-tune models for specific use cases

## License

This project is for educational and research purposes. Please respect LinkedIn's terms of service when using the generated search queries. 