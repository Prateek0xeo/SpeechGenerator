from crewai import Agent, Crew, Process, Task
from crewai_tools import SerperDevTool
import pandas as pd
import json
from typing import List
from dotenv import load_dotenv
import os

class SpeechGenerator:
    """SpeechGenerator crew"""

    def __init__(self):
        load_dotenv()  # Load environment variables
        self.search_tool = SerperDevTool()  # Initialize SerperDevTool
        self.agents = []
        self.tasks = []

    def _create_researcher(self) -> Agent:
        return Agent(
            role='News Fetcher',
            goal='Search for recent news articles or blogs on solar energy',
            backstory='Expert in scouring the web for the latest solar energy news using search tools.',
            tools=[self.search_tool],
            verbose=True
        )

    def _create_reporting_analyst(self) -> Agent:
        return Agent(
            role='Speech Writer',
            goal='Convert news articles into engaging 60-second reel content speech scripts',
            backstory='Skilled in crafting concise, conversational, and engaging scripts for social media reels.',
            llm='groq/llama-3.3-70b-versatile',  # Updated to include provider 'groq'
            verbose=True
        )

    def _create_research_task(self) -> Task:
        return Task(
            description='Search for 5 recent news articles or blogs about solar energy from the internet. Return the title, date, URL, and a brief summary (50-100 words) for each article in a structured JSON format.',
            agent=self._create_researcher(),
            expected_output='A JSON list of 5 recent solar energy articles with their title, date, URL, and summary.'
        )

    def _create_reporting_task(self) -> Task:
        return Task(
            description='Take the JSON list of 5 solar energy articles and convert each into a 60-second reel content speech script (100-150 words). Each script should be conversational, engaging, and suitable for a social media audience, summarizing the article’s key points and ending with a call-to-action (e.g., "Drop your thoughts below!"). Output the scripts in a JSON list.',
            agent=self._create_reporting_analyst(),
            expected_output='A JSON list of five 60-second reel speech scripts, each summarizing one article.',
            output_file='speeches.json'  # Temporary JSON output for debugging
        )

    def create_crew(self) -> Crew:
        """Creates the SpeechGenerator crew"""
        self.agents = [self._create_researcher(), self._create_reporting_analyst()]
        self.tasks = [self._create_research_task(), self._create_reporting_task()]
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True
        )

    def run(self):
        """Execute the crew and save results to Excel"""
        crew = self.create_crew()
        result = crew.kickoff()

        # Parse task outputs (assuming JSON format)
        try:
            articles = json.loads(self.tasks[0].output.raw)  # research_task output
            speeches = json.loads(self.tasks[1].output.raw)  # reporting_task output
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            return

        # Create data for Excel
        data = []
        for article, speech in zip(articles, speeches):
            data.append({
                'Title': article.get('title', ''),
                'Date': article.get('date', ''),
                'URL': article.get('url', ''),
                'Speech Script': speech
            })

        # Save to Excel
        df = pd.DataFrame(data)
        df.to_excel('solar_speeches.xlsx', index=False)
        print("Speeches saved to solar_speeches.xlsx")

if __name__ == "__main__":
    speech_generator = SpeechGenerator()
    speech_generator.run()