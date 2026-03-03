#!/usr/bin/env python3
"""
AI DevOps Framework — LLM-Powered Infrastructure Code Generator (v2)

Transforms high-level prompts into production-ready infrastructure code
using OpenAI GPT or Google Gemini. Supports interactive chat, code
generation, and infrastructure analysis.

Usage:
    python devops_engine.py generate --prompt "Deploy Redis on AWS with monitoring"
    python devops_engine.py chat
    python devops_engine.py explain --dir ./infra

Author: Ram Chandra Chintala
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import click
import yaml
from jinja2 import Environment, FileSystemLoader
from rich import print as rprint
from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.tree import Tree

# ============================================================
# Constants & Keyword Maps
# ============================================================

CLOUD_KEYWORDS = {
    "aws": ["aws", "amazon", "eks", "msk", "s3", "ec2", "lambda", "rds", "elasticache", "sqs", "sns", "dynamodb", "ecs", "fargate", "cloudfront"],
    "gcp": ["gcp", "google", "gke", "gcs", "cloud run", "bigquery", "cloud sql", "memorystore", "pubsub", "cloud functions"],
    "azure": ["azure", "microsoft", "aks", "blob", "event hubs", "cosmos", "azure sql", "azure redis", "azure functions"],
}

SERVICE_KEYWORDS = {
    "kafka": ["kafka", "streaming", "event-driven", "msk", "strimzi", "confluent", "broker", "topics", "consumer", "producer"],
    "kubernetes": ["kubernetes", "k8s", "eks", "gke", "aks", "cluster", "container", "helm", "pod", "deployment", "ingress"],
    "monitoring": ["monitoring", "prometheus", "grafana", "observability", "metrics", "dashboard", "alerting", "alerts", "elk", "logging"],
    "cicd": ["ci/cd", "pipeline", "cicd", "deployment pipeline", "build", "release", "gitops", "argocd"],
    "security": ["security", "opa", "vault", "rbac", "encryption", "tls", "certificates", "devsecops", "scanning", "compliance"],
    "redis": ["redis", "cache", "caching", "elasticache", "memorystore", "session store", "key-value"],
    "postgresql": ["postgresql", "postgres", "rds", "database", "sql", "cloud sql", "azure sql", "relational"],
    "rabbitmq": ["rabbitmq", "rabbit", "message queue", "amqp", "messaging"],
    "nginx": ["nginx", "ingress", "reverse proxy", "load balancer", "web server", "api gateway"],
    "elasticsearch": ["elasticsearch", "elastic", "opensearch", "search", "elk", "log aggregation"],
    "mysql": ["mysql", "mariadb", "rds mysql", "aurora"],
    "mongodb": ["mongodb", "mongo", "documentdb", "nosql"],
}

CICD_KEYWORDS = {
    "jenkins": ["jenkins", "jenkinsfile"],
    "github-actions": ["github actions", "github", "gh actions"],
    "gitlab-ci": ["gitlab ci", "gitlab", "gitlab-ci"],
    "argocd": ["argocd", "argo cd", "gitops"],
}

BASE_DIR = Path(__file__).parent.resolve()
PROMPTS_DIR = BASE_DIR / "engine" / "prompts"
TEMPLATES_DIR = BASE_DIR / "templates"

console = Console()


# ============================================================
# Prompt Parser (Enhanced with LLM intent detection)
# ============================================================

def parse_prompt(prompt: str) -> dict[str, Any]:
    """Parse a natural language prompt into a structured configuration."""
    prompt_lower = prompt.lower()

    # Detect cloud providers
    providers = []
    for provider, keywords in CLOUD_KEYWORDS.items():
        if any(kw in prompt_lower for kw in keywords):
            providers.append(provider)

    # Detect services
    services = []
    for service, keywords in SERVICE_KEYWORDS.items():
        if any(kw in prompt_lower for kw in keywords):
            services.append(service)

    # Detect CI/CD platforms
    cicd = []
    for platform, keywords in CICD_KEYWORDS.items():
        if any(kw in prompt_lower for kw in keywords):
            cicd.append(platform)

    # Detect intent
    intent = detect_intent(prompt_lower)

    config = {
        "prompt": prompt,
        "providers": providers or ["aws"],
        "services": services or ["kubernetes"],
        "cicd": cicd or ["github-actions"],
        "intent": intent,
        "environment": "dev",
        "include_monitoring": "monitoring" in services or "monitor" in prompt_lower,
        "include_security": "security" in services or "secur" in prompt_lower,
        "include_cicd": bool(cicd) or "ci" in prompt_lower or "pipeline" in prompt_lower,
    }

    return config


def detect_intent(prompt_lower: str) -> str:
    """Detect the user's intent from the prompt."""
    if any(w in prompt_lower for w in ["explain", "what is", "how does", "describe", "tell me"]):
        return "explain"
    elif any(w in prompt_lower for w in ["troubleshoot", "debug", "fix", "error", "issue", "problem"]):
        return "troubleshoot"
    elif any(w in prompt_lower for w in ["optimize", "improve", "performance", "tune", "scale"]):
        return "optimize"
    elif any(w in prompt_lower for w in ["compare", "difference", "vs", "versus"]):
        return "compare"
    elif any(w in prompt_lower for w in ["best practice", "recommend", "suggest", "should i"]):
        return "advise"
    elif any(w in prompt_lower for w in ["create", "deploy", "setup", "install", "build", "provision", "generate", "make"]):
        return "generate"
    elif any(w in prompt_lower for w in ["destroy", "delete", "remove", "teardown"]):
        return "destroy"
    elif any(w in prompt_lower for w in ["upgrade", "update", "migrate", "patch"]):
        return "upgrade"
    else:
        return "generate"


# ============================================================
# LLM Integration
# ============================================================

def get_llm_provider(provider_name: str = "auto", model: str = None):
    """Get the configured LLM provider."""
    from engine.llm_provider import get_provider
    return get_provider(provider_name=provider_name, model=model, max_tokens=8192)


def load_expert_prompt(domain: str) -> str:
    """Load an expert system prompt for a given domain."""
    prompt_file = PROMPTS_DIR / f"{domain}_expert.txt"
    if prompt_file.exists():
        return prompt_file.read_text(encoding="utf-8")
    return f"You are a Senior DevOps Engineer. Generate production-ready {domain} configurations."


def select_experts(config: dict[str, Any]) -> list[str]:
    """Select the relevant expert domains based on parsed config."""
    experts = []
    services = config.get("services", [])

    # Always include terraform for infrastructure requests
    if config["intent"] in ("generate", "upgrade", "destroy"):
        experts.append("terraform")

    if any(s in services for s in ("kubernetes", "kafka", "redis", "postgresql", "rabbitmq", "nginx", "elasticsearch")):
        experts.append("kubernetes")

    if config.get("include_cicd"):
        experts.append("cicd")

    if config.get("include_security"):
        experts.append("security")

    if config.get("include_monitoring"):
        experts.append("monitoring")

    return experts or ["terraform"]


def build_generation_prompt(config: dict[str, Any]) -> str:
    """Build a comprehensive prompt for the LLM based on parsed config."""
    parts = [
        f"User Request: {config['prompt']}\n",
        f"Cloud Provider(s): {', '.join(config['providers'])}",
        f"Services: {', '.join(config['services'])}",
        f"CI/CD Platform(s): {', '.join(config['cicd'])}",
        f"Environment: {config['environment']}",
        f"Include Monitoring: {config['include_monitoring']}",
        f"Include Security: {config['include_security']}",
        "\nGenerate complete, production-ready code. For each file, use this exact format:",
        "\n### FILE: path/to/file.ext",
        "```language",
        "<code>",
        "```",
        "\nGenerate ALL necessary files: Terraform modules, K8s manifests, pipeline configs, etc.",
        "Make the code COMPLETE and DEPLOYABLE — no placeholders, no TODOs.",
    ]
    return "\n".join(parts)


def llm_generate(config: dict[str, Any], provider_name: str = "auto", model: str = None) -> str:
    """Generate infrastructure code using the LLM."""
    provider = get_llm_provider(provider_name, model)
    experts = select_experts(config)

    # Combine expert prompts
    system_prompt_parts = []
    for expert in experts:
        system_prompt_parts.append(load_expert_prompt(expert))
    system_prompt = "\n\n---\n\n".join(system_prompt_parts)

    user_prompt = build_generation_prompt(config)

    console.print(f"\n[cyan]🤖 Using LLM: {provider.model}[/cyan]")
    console.print(f"[cyan]📋 Experts: {', '.join(experts)}[/cyan]\n")

    # Stream the response
    full_response = []
    with Live(console=console, refresh_per_second=4) as live:
        for chunk in provider.generate_stream(system_prompt, user_prompt):
            full_response.append(chunk)
            # Show a progress indicator
            text = "".join(full_response)
            lines = text.count("\n")
            files = text.count("### FILE:")
            live.update(
                Panel(
                    f"[green]Generating...[/green]  Lines: {lines}  Files: {files}",
                    title="🔄 AI Generation",
                )
            )

    return "".join(full_response)


def llm_answer(question: str, provider_name: str = "auto", model: str = None) -> str:
    """Get a direct answer to a DevOps question using the LLM."""
    provider = get_llm_provider(provider_name, model)

    system_prompt = """You are a Senior DevOps/Platform Engineer with 15+ years of production experience.
Answer questions directly, concisely, and accurately.

RULES:
1. Give concrete, actionable answers — not vague generalizations
2. Include code examples when relevant (Terraform, K8s YAML, shell commands)
3. Mention specific tools, versions, and configurations
4. When comparing options, use tables
5. Always mention security and production best practices
6. If the question involves architecture, describe the components and data flow
7. Format your response in clear markdown with headers, code blocks, and bullet points
"""

    full_response = []
    with Live(console=console, refresh_per_second=4) as live:
        for chunk in provider.generate_stream(system_prompt, question):
            full_response.append(chunk)
            live.update(Panel("".join(full_response[-200:]), title="🤖 Thinking..."))

    return "".join(full_response)


def llm_explain(directory: str, provider_name: str = "auto", model: str = None) -> str:
    """Analyze existing infrastructure code and explain it."""
    provider = get_llm_provider(provider_name, model)

    # Collect files from the directory
    dir_path = Path(directory)
    files_content = []
    for ext in ("*.tf", "*.yaml", "*.yml", "*.json", "*.rego", "*.py", "Jenkinsfile", "Dockerfile", "Makefile"):
        for f in dir_path.rglob(ext):
            try:
                content = f.read_text(encoding="utf-8")
                rel_path = f.relative_to(dir_path)
                files_content.append(f"### FILE: {rel_path}\n```\n{content}\n```")
            except Exception:
                pass

    if not files_content:
        return "No infrastructure files found in the specified directory."

    system_prompt = """You are a Senior Infrastructure Architect reviewing existing DevOps code.

Analyze the provided infrastructure code and give a comprehensive explanation:
1. **Architecture Overview** — What does this infrastructure deploy?
2. **Components** — List all resources/services with their purpose
3. **Security Assessment** — Rate security posture, identify gaps
4. **Cost Estimation** — Rough monthly cost estimate
5. **Improvement Suggestions** — Specific changes to improve reliability, security, performance
6. **Risk Analysis** — What could go wrong in production?

Be specific and actionable. Use tables where appropriate."""

    user_prompt = f"Analyze these infrastructure files:\n\n{''.join(files_content[:50])}"

    return provider.generate(system_prompt, user_prompt)


# ============================================================
# Project Generator (Template-based fallback)
# ============================================================

def load_defaults() -> dict[str, Any]:
    """Load the default configuration from config/defaults.yaml."""
    config_path = BASE_DIR / "config" / "defaults.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def copy_static_files(src_dir: Path, dest_dir: Path, pattern: str = "**/*"):
    """Copy static (non-template) files from source to destination."""
    for src_file in src_dir.glob(pattern):
        if src_file.is_file() and not src_file.suffix == ".j2":
            rel_path = src_file.relative_to(src_dir)
            dest_file = dest_dir / rel_path
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dest_file)


def render_templates(
    template_dir: Path,
    output_dir: Path,
    context: dict[str, Any],
    pattern: str = "**/*.j2",
):
    """Render Jinja2 templates into the output directory."""
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    for template_file in template_dir.rglob(pattern):
        if template_file.is_file():
            rel_path = template_file.relative_to(template_dir)
            output_name = str(rel_path).replace(".j2", "")
            output_path = output_dir / output_name
            output_path.parent.mkdir(parents=True, exist_ok=True)
            template = env.get_template(str(rel_path))
            rendered = template.render(**context)
            with open(output_path, "w", newline="\n") as f:
                f.write(rendered)


def generate_from_templates(config: dict[str, Any], output_dir: Path, defaults: dict[str, Any]):
    """Generate a project from pre-built templates (non-LLM fallback)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    services = config.get("services", [])
    providers = config.get("providers", ["aws"])

    # Copy relevant module files
    for provider in providers:
        provider_dir = BASE_DIR / "modules" / provider
        if provider_dir.exists():
            dest = output_dir / "modules" / provider
            shutil.copytree(provider_dir, dest, dirs_exist_ok=True)

        infra_dir = BASE_DIR / "infra" / provider
        if infra_dir.exists():
            dest = output_dir / "infra" / provider
            shutil.copytree(infra_dir, dest, dirs_exist_ok=True)

    # Copy environment configs
    env_dir = BASE_DIR / "infra" / "environments"
    if env_dir.exists():
        dest = output_dir / "infra" / "environments"
        shutil.copytree(env_dir, dest, dirs_exist_ok=True)

    # Copy K8s manifests
    k8s_dir = BASE_DIR / "k8s"
    if k8s_dir.exists():
        dest = output_dir / "k8s"
        shutil.copytree(k8s_dir, dest, dirs_exist_ok=True)

    # Copy CI/CD pipelines
    for cicd in config.get("cicd", []):
        cicd_dir = BASE_DIR / "pipelines"
        if cicd_dir.exists():
            dest = output_dir / "pipelines"
            shutil.copytree(cicd_dir, dest, dirs_exist_ok=True)
            break

    # Copy security
    if config.get("include_security"):
        sec_dir = BASE_DIR / "security"
        if sec_dir.exists():
            dest = output_dir / "security"
            shutil.copytree(sec_dir, dest, dirs_exist_ok=True)

    # Copy monitoring
    if config.get("include_monitoring"):
        mon_dir = BASE_DIR / "monitoring"
        if mon_dir.exists():
            dest = output_dir / "monitoring"
            shutil.copytree(mon_dir, dest, dirs_exist_ok=True)

    # Copy other files
    for f in ["Makefile", "README.md", "requirements.txt", ".gitignore", "LICENSE"]:
        src = BASE_DIR / f
        if src.exists():
            shutil.copy2(src, output_dir / f)

    # Copy config
    config_dir = BASE_DIR / "config"
    if config_dir.exists():
        dest = output_dir / "config"
        shutil.copytree(config_dir, dest, dirs_exist_ok=True)


def save_llm_output(llm_output: str, output_dir: Path) -> int:
    """Parse LLM output and save generated files."""
    from engine.llm_provider import extract_code_blocks, save_code_blocks

    blocks = extract_code_blocks(llm_output)
    if blocks:
        save_code_blocks(blocks, output_dir)
    return len(blocks)


# ============================================================
# Validation
# ============================================================

def validate_output(output_dir: Path) -> dict[str, Any]:
    """Validate the generated output directory."""
    results = {"total_files": 0, "tf_files": 0, "yaml_files": 0, "errors": [], "warnings": []}

    for f in output_dir.rglob("*"):
        if f.is_file():
            results["total_files"] += 1
            if f.suffix == ".tf":
                results["tf_files"] += 1
            elif f.suffix in (".yaml", ".yml"):
                results["yaml_files"] += 1

    # Check for key files
    if results["tf_files"] == 0:
        results["warnings"].append("No Terraform files found")
    if results["yaml_files"] == 0:
        results["warnings"].append("No YAML files found")
    if results["total_files"] == 0:
        results["errors"].append("No files generated")

    # Try terraform validate if available
    for tf_dir in output_dir.rglob("main.tf"):
        parent = tf_dir.parent
        try:
            result = subprocess.run(
                ["terraform", "fmt", "-check", "-diff", str(parent)],
                capture_output=True, text=True, timeout=30,
            )
            if result.returncode != 0:
                results["warnings"].append(f"Terraform format issues in {parent.relative_to(output_dir)}")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

    return results


# ============================================================
# Display Helpers
# ============================================================

def display_config(config: dict[str, Any]):
    """Display the parsed configuration as a rich table."""
    table = Table(title="📋 Parsed Configuration", show_header=True, header_style="bold cyan")
    table.add_column("Setting", style="bold")
    table.add_column("Value")

    table.add_row("Prompt", config["prompt"][:80] + "..." if len(config["prompt"]) > 80 else config["prompt"])
    table.add_row("Intent", config["intent"])
    table.add_row("Cloud Providers", ", ".join(config["providers"]))
    table.add_row("Services", ", ".join(config["services"]))
    table.add_row("CI/CD", ", ".join(config["cicd"]))
    table.add_row("Monitoring", "✅" if config["include_monitoring"] else "❌")
    table.add_row("Security", "✅" if config["include_security"] else "❌")

    console.print(table)


def display_tree(output_dir: Path):
    """Display the generated project structure as a tree."""
    tree = Tree(f"📁 [bold blue]{output_dir.name}[/bold blue]")

    def add_to_tree(parent_tree, path, depth=0):
        if depth > 4:
            return
        items = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
        for item in items:
            if item.name.startswith(".") and item.name not in (".gitignore",):
                continue
            if item.is_dir():
                branch = parent_tree.add(f"📁 [blue]{item.name}[/blue]")
                add_to_tree(branch, item, depth + 1)
            else:
                icon = "🟩" if item.suffix == ".tf" else "📄" if item.suffix in (".yaml", ".yml") else "📝"
                parent_tree.add(f"{icon} {item.name}")

    if output_dir.exists():
        add_to_tree(tree, output_dir)
    console.print(tree)


# ============================================================
# CLI Commands
# ============================================================

@click.group()
@click.version_option(version="2.0.0")
def cli():
    """🚀 AI DevOps Framework — LLM-Powered Infrastructure Generator (v2)"""
    pass


@cli.command()
@click.option("--prompt", "-p", required=True, help="Natural language prompt describing infrastructure")
@click.option("--output", "-o", default="./generated", help="Output directory")
@click.option("--provider", type=click.Choice(["auto", "openai", "gemini"]), default="auto", help="LLM provider")
@click.option("--model", "-m", default=None, help="Specific model name")
@click.option("--use-templates", is_flag=True, help="Use pre-built templates instead of LLM")
@click.option("--dry-run", is_flag=True, help="Parse prompt and show config without generating")
def generate(prompt: str, output: str, provider: str, model: str, use_templates: bool, dry_run: bool):
    """Generate infrastructure from a natural language prompt."""
    console.print(Panel("🚀 AI DevOps Framework v2 — LLM-Powered Generation", style="bold green"))

    # Parse the prompt
    config = parse_prompt(prompt)
    display_config(config)

    if dry_run:
        console.print("\n[yellow]🔍 Dry run — no files generated.[/yellow]")
        return

    output_dir = Path(output)

    if use_templates:
        # Fallback to template-based generation
        console.print("\n[cyan]📁 Using pre-built templates...[/cyan]")
        defaults = load_defaults()
        generate_from_templates(config, output_dir, defaults)
        console.print(f"\n[green]✅ Generated {sum(1 for _ in output_dir.rglob('*') if _.is_file())} files[/green]")
    else:
        # LLM-powered generation
        try:
            console.print("\n[cyan]🤖 Generating with AI...[/cyan]")
            llm_output = llm_generate(config, provider, model)

            output_dir.mkdir(parents=True, exist_ok=True)
            file_count = save_llm_output(llm_output, output_dir)

            if file_count > 0:
                console.print(f"\n[green]✅ AI generated {file_count} files[/green]")
            else:
                console.print("\n[yellow]⚠️  LLM didn't produce parseable files. Falling back to templates...[/yellow]")
                defaults = load_defaults()
                generate_from_templates(config, output_dir, defaults)
                console.print(f"\n[green]✅ Generated from templates[/green]")

        except (ImportError, ValueError) as e:
            console.print(f"\n[yellow]⚠️  LLM unavailable ({e}). Falling back to templates...[/yellow]")
            defaults = load_defaults()
            generate_from_templates(config, output_dir, defaults)

    display_tree(output_dir)

    # Validate
    results = validate_output(output_dir)
    if results["errors"]:
        for err in results["errors"]:
            console.print(f"  [red]❌ {err}[/red]")
    if results["warnings"]:
        for warn in results["warnings"]:
            console.print(f"  [yellow]⚠️  {warn}[/yellow]")

    console.print(f"\n[bold]📊 Total: {results['total_files']} files | {results['tf_files']} Terraform | {results['yaml_files']} YAML[/bold]")


@cli.command()
@click.option("--provider", type=click.Choice(["auto", "openai", "gemini"]), default="auto", help="LLM provider")
@click.option("--model", "-m", default=None, help="Specific model name")
def chat(provider: str, model: str):
    """Interactive DevOps chat — ask anything, get real answers with code."""
    console.print(Panel(
        "[bold]🤖 AI DevOps Assistant (Interactive Mode)[/bold]\n\n"
        "Ask any DevOps question and get production-ready answers with code.\n\n"
        "Examples:\n"
        "  • How do I deploy Redis on Kubernetes with HA?\n"
        "  • Compare EKS vs GKE vs AKS for production\n"
        "  • Generate a Terraform module for RDS PostgreSQL\n"
        "  • What's the best monitoring setup for Kafka?\n"
        "  • Troubleshoot: Kafka consumer lag keeps increasing\n\n"
        "Type [bold cyan]quit[/bold cyan] or [bold cyan]exit[/bold cyan] to end the session.\n"
        "Type [bold cyan]save <path>[/bold cyan] to save the last response to a file.\n"
        "Type [bold cyan]generate <prompt>[/bold cyan] to generate files from a prompt.",
        title="🚀 AI DevOps Framework v2",
        style="cyan",
    ))

    try:
        llm = get_llm_provider(provider, model)
        console.print(f"[dim]Connected to: {llm.model}[/dim]\n")
    except (ImportError, ValueError) as e:
        console.print(f"[red]❌ {e}[/red]")
        console.print("[yellow]Set OPENAI_API_KEY or GOOGLE_API_KEY to enable AI chat.[/yellow]")
        return

    system_prompt = """You are a Senior DevOps/Platform Engineer and Infrastructure Architect with 15+ years of hands-on experience.

BEHAVIOR:
1. Give DIRECT, SPECIFIC answers — not vague advice
2. Always include working code examples (Terraform, K8s YAML, shell, Python)
3. When asked to create something, produce COMPLETE, DEPLOYABLE code
4. When comparing options, use tables with clear criteria
5. When troubleshooting, give a step-by-step diagnostic checklist
6. Mention security best practices in every answer
7. Include cost implications when relevant
8. Format responses in clean markdown with headers and code blocks

YOU KNOW:
- Terraform (AWS, GCP, Azure) at expert level
- Kubernetes (EKS, GKE, AKS), Helm, operators
- Kafka (Strimzi, MSK, Confluent), Redis, PostgreSQL, RabbitMQ
- CI/CD (Jenkins, GitHub Actions, GitLab CI, ArgoCD)
- Monitoring (Prometheus, Grafana, ELK, Datadog)
- Security (OPA, Vault, IAM, RBAC, NetworkPolicy)
- Docker, containerd, Linux, networking
"""

    conversation = []
    last_response = ""

    while True:
        try:
            user_input = Prompt.ask("\n[bold green]You[/bold green]")
        except (KeyboardInterrupt, EOFError):
            break

        if not user_input.strip():
            continue

        cmd = user_input.strip().lower()

        if cmd in ("quit", "exit", "q"):
            console.print("[dim]Goodbye! 👋[/dim]")
            break

        if cmd.startswith("save "):
            save_path = user_input.strip()[5:].strip()
            if last_response:
                Path(save_path).parent.mkdir(parents=True, exist_ok=True)
                Path(save_path).write_text(last_response, encoding="utf-8")
                console.print(f"[green]✅ Saved to {save_path}[/green]")
            else:
                console.print("[yellow]Nothing to save yet.[/yellow]")
            continue

        if cmd.startswith("generate "):
            gen_prompt = user_input.strip()[9:].strip()
            config = parse_prompt(gen_prompt)
            display_config(config)
            try:
                llm_output = llm_generate(config, provider, model)
                output_dir = Path("./generated")
                output_dir.mkdir(parents=True, exist_ok=True)
                file_count = save_llm_output(llm_output, output_dir)
                console.print(f"\n[green]✅ Generated {file_count} files in ./generated/[/green]")
                display_tree(output_dir)
            except Exception as e:
                console.print(f"[red]Generation error: {e}[/red]")
            continue

        # Regular question — get a direct answer
        conversation.append({"role": "user", "content": user_input})

        console.print()
        try:
            if hasattr(llm, 'chat'):
                response = llm.chat(system_prompt, conversation)
            else:
                response = llm.generate(system_prompt, user_input)

            last_response = response
            conversation.append({"role": "assistant", "content": response})

            # Render as markdown
            console.print(Markdown(response))

        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            conversation.pop()  # Remove failed message


@cli.command()
@click.option("--prompt", "-p", required=True, help="DevOps question to answer")
@click.option("--provider", type=click.Choice(["auto", "openai", "gemini"]), default="auto", help="LLM provider")
@click.option("--model", "-m", default=None, help="Specific model name")
@click.option("--output", "-o", default=None, help="Save response to file")
def ask(prompt: str, provider: str, model: str, output: str):
    """Ask a DevOps question and get a direct, expert answer."""
    console.print(Panel("🤖 AI DevOps Assistant — Direct Answer", style="bold cyan"))

    try:
        response = llm_answer(prompt, provider, model)
        console.print()
        console.print(Markdown(response))

        if output:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            Path(output).write_text(response, encoding="utf-8")
            console.print(f"\n[green]✅ Saved to {output}[/green]")

    except (ImportError, ValueError) as e:
        console.print(f"[red]❌ {e}[/red]")
        console.print("[yellow]Set OPENAI_API_KEY or GOOGLE_API_KEY to enable AI answers.[/yellow]")


@cli.command()
@click.option("--dir", "-d", required=True, help="Directory containing infrastructure code")
@click.option("--provider", type=click.Choice(["auto", "openai", "gemini"]), default="auto", help="LLM provider")
@click.option("--model", "-m", default=None, help="Specific model name")
@click.option("--output", "-o", default=None, help="Save analysis to file")
def explain(dir: str, provider: str, model: str, output: str):
    """Analyze existing infrastructure code and explain it."""
    console.print(Panel("🔍 AI Infrastructure Analyzer", style="bold cyan"))

    dir_path = Path(dir)
    if not dir_path.exists():
        console.print(f"[red]❌ Directory not found: {dir}[/red]")
        return

    file_count = sum(1 for _ in dir_path.rglob("*") if _.is_file())
    console.print(f"[cyan]Analyzing {file_count} files in {dir}...[/cyan]\n")

    try:
        response = llm_explain(dir, provider, model)
        console.print(Markdown(response))

        if output:
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            Path(output).write_text(response, encoding="utf-8")
            console.print(f"\n[green]✅ Analysis saved to {output}[/green]")

    except (ImportError, ValueError) as e:
        console.print(f"[red]❌ {e}[/red]")
        console.print("[yellow]Set OPENAI_API_KEY or GOOGLE_API_KEY to enable AI analysis.[/yellow]")


@cli.command()
@click.option("--dir", "-d", default=".", help="Directory to validate")
def validate(dir: str):
    """Validate generated infrastructure code."""
    console.print(Panel("🔍 Validating Infrastructure Code", style="bold cyan"))
    output_dir = Path(dir)
    results = validate_output(output_dir)

    table = Table(title="Validation Results", show_header=True)
    table.add_column("Check", style="bold")
    table.add_column("Result")

    table.add_row("Total Files", str(results["total_files"]))
    table.add_row("Terraform Files", str(results["tf_files"]))
    table.add_row("YAML Files", str(results["yaml_files"]))
    table.add_row("Errors", f"[red]{len(results['errors'])}[/red]" if results["errors"] else "[green]0[/green]")
    table.add_row("Warnings", f"[yellow]{len(results['warnings'])}[/yellow]" if results["warnings"] else "[green]0[/green]")

    console.print(table)

    for err in results["errors"]:
        console.print(f"  [red]❌ {err}[/red]")
    for warn in results["warnings"]:
        console.print(f"  [yellow]⚠️  {warn}[/yellow]")


@cli.command()
@click.option("--prompt", "-p", required=True, help="Prompt to analyze")
def analyze(prompt: str):
    """Analyze a prompt and show what would be generated (no files created)."""
    config = parse_prompt(prompt)
    display_config(config)
    experts = select_experts(config)
    console.print(f"\n[cyan]🧠 Selected Experts: {', '.join(experts)}[/cyan]")


if __name__ == "__main__":
    cli()
