import os
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from dotenv import load_dotenv

# Import the file writer tool
from minersweeper.tools.file_writer_tool import FileWriterTool

# Load environment variables
load_dotenv()

@CrewBase
class Minersweeper():
    """Minersweeper crew"""

    agents_config_path = 'config/minersweeper_agents.yaml'
    tasks_config_path = 'config/minersweeper_tasks.yaml'

    agents: List[BaseAgent]
    tasks: List[Task]

    # Product Manager Agent
    @agent
    def product_manager(self) -> Agent:
        from langchain_openai import ChatOpenAI
        return Agent(
            config=self.agents_config['product_manager'], # type: ignore[index]
            verbose=True,
            llm=ChatOpenAI(
                model=os.getenv("MODEL_NAME", "qwen-max"),
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
                temperature=0.7
            )
        )

    # Programmer Agent
    @agent
    def programmer(self) -> Agent:
        from langchain_openai import ChatOpenAI
        return Agent(
            config=self.agents_config['programmer'], # type: ignore[index]
            verbose=True,
            tools=[FileWriterTool()],
            llm=ChatOpenAI(
                model=os.getenv("MODEL_NAME", "qwen-max"),
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
                temperature=0.5
            )
        )

    # Tester Agent
    @agent
    def tester(self) -> Agent:
        from langchain_openai import ChatOpenAI
        return Agent(
            config=self.agents_config['tester'], # type: ignore[index]
            verbose=True,
            llm=ChatOpenAI(
                model=os.getenv("MODEL_NAME", "qwen-max"),
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
                temperature=0.3
            )
        )

    # Product Vision Task
    @task
    def product_vision_task(self) -> Task:
        return Task(
            config=self.tasks_config['product_vision_task'], # type: ignore[index]
        )

    # Development Task
    @task
    def development_task(self) -> Task:
        return Task(
            config=self.tasks_config['development_task'], # type: ignore[index]
        )

    # Testing Task
    @task
    def testing_task(self) -> Task:
        return Task(
            config=self.tasks_config['testing_task'], # type: ignore[index]
        )

    # Bug Fix Task
    @task
    def bug_fix_task(self) -> Task:
        return Task(
            config=self.tasks_config['bug_fix_task'], # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Minersweeper development crew"""
        from langchain_openai import ChatOpenAI
        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.hierarchical,
            manager_llm=ChatOpenAI(
                model=os.getenv("MODEL_NAME", "qwen-max"),
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
            ),
            verbose=True,
            memory=True,
        )
