#!/usr/bin/env python3
"""
AI DevOps Framework — Intelligent Infrastructure Code Generator

Transforms high-level prompts into production-ready infrastructure code,
CI/CD pipelines, Kafka deployments, security controls, and observability stacks.

Author: Ram Chandra Chintala
"""

import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

import click
import yaml
from jinja2 import Environment, FileSystemLoader
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.tree import Tree

console = Console()

# ============================================================
# Prompt Parser — Extracts intent from natural language
# ============================================================

CLOUD_KEYWORDS = {
    "aws": ["aws", "amazon", "eks", "msk", "s3", "ec2", "lambda"],
    "gcp": ["gcp", "google", "gke", "gcs", "cloud run", "bigquery"],
    "azure": ["azure", "microsoft", "aks", "blob", "event hubs"],
}

SERVICE_KEYWORDS = {
    "kafka": ["kafka", "streaming", "event-driven", "msk", "strimzi", "confluent", "broker"],
    "kubernetes": ["kubernetes", "k8s", "eks", "gke", "aks", "cluster", "container", "helm"],
    "monitoring": ["monitoring", "observability", "prometheus", "grafana", "elk", "logging", "alerting", "dashboard"],
    "cicd": ["ci/cd", "cicd", "pipeline", "jenkins", "github actions", "gitlab ci", "deployment", "automation"],
    "security": ["security", "devsecops", "scanning", "vault", "opa", "policy", "trivy", "tfsec", "sast", "dast"],
    "networking": ["networking", "vpc", "vnet", "subnet", "nat", "firewall", "load balancer"],
}

CICD_KEYWORDS = {
    "jenkins": ["jenkins", "jenkinsfile"],
    "github-actions": ["github actions", "github", "gh actions"],
    "gitlab-ci": ["gitlab ci", "gitlab", "gitlab-ci"],
}


def parse_prompt(prompt: str) -> dict[str, Any]:
    """Parse a natural language prompt into a structured configuration."""
    prompt_lower = prompt.lower()
    config = {
        "cloud_providers": [],
        "services": [],
        "cicd_platforms": [],
        "environments": ["dev", "staging", "prod"],
    }

    # Detect cloud providers
    for provider, keywords in CLOUD_KEYWORDS.items():
        if any(kw in prompt_lower for kw in keywords):
            config["cloud_providers"].append(provider)

    # Default to AWS if no provider detected
    if not config["cloud_providers"]:
        config["cloud_providers"] = ["aws"]

    # Detect services
    for service, keywords in SERVICE_KEYWORDS.items():
        if any(kw in prompt_lower for kw in keywords):
            config["services"].append(service)

    # If Kafka is mentioned, automatically include kubernetes
    if "kafka" in config["services"] and "kubernetes" not in config["services"]:
        config["services"].append("kubernetes")

    # Default: include everything if minimal info provided
    if len(config["services"]) <= 1:
        config["services"] = list(SERVICE_KEYWORDS.keys())

    # Detect CI/CD platform
    for platform, keywords in CICD_KEYWORDS.items():
        if any(kw in prompt_lower for kw in keywords):
            config["cicd_platforms"].append(platform)

    if not config["cicd_platforms"]:
        config["cicd_platforms"] = ["github-actions"]

    return config


# ============================================================
# Project Generator — Assembles files from templates
# ============================================================

BASE_DIR = Path(__file__).parent.resolve()
TEMPLATES_DIR = BASE_DIR / "templates"


def load_defaults() -> dict[str, Any]:
    """Load the default configuration from config/defaults.yaml."""
    config_path = BASE_DIR / "config" / "defaults.yaml"
    if config_path.exists():
        with open(config_path, "r") as f:
            return yaml.safe_load(f)
    return {}


def copy_static_files(src_dir: Path, dest_dir: Path, pattern: str = "**/*"):
    """Copy static (non-template) files from source to destination."""
    for src_file in src_dir.glob(pattern):
        if src_file.is_file() and not src_file.suffix == ".j2":
            rel = src_file.relative_to(src_dir)
            dest_file = dest_dir / rel
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dest_file)


def render_templates(
    template_dir: Path,
    output_dir: Path,
    context: dict[str, Any],
    pattern: str = "**/*.j2",
):
    """Render Jinja2 templates into the output directory."""
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        keep_trailing_newline=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )

    for tmpl_path in template_dir.glob(pattern):
        if tmpl_path.is_file():
            rel = tmpl_path.relative_to(template_dir)
            # Remove .j2 extension in output
            out_name = str(rel).replace(".j2", "")
            out_path = output_dir / out_name
            out_path.parent.mkdir(parents=True, exist_ok=True)

            template = env.get_template(str(rel).replace("\\", "/"))
            rendered = template.render(**context)

            with open(out_path, "w", newline="\n") as f:
                f.write(rendered)


def generate_project(config: dict[str, Any], output_dir: Path, defaults: dict[str, Any]):
    """Generate a complete DevOps project from the parsed configuration."""
    output_dir.mkdir(parents=True, exist_ok=True)

    context = {
        **defaults,
        "cloud_providers": config["cloud_providers"],
        "services": config["services"],
        "cicd_platforms": config["cicd_platforms"],
        "environments": config["environments"],
    }

    components = []

    # Determine which components to generate
    for provider in config["cloud_providers"]:
        components.append(f"infra/{provider}")
        components.append(f"modules/{provider}")

    if "kubernetes" in config["services"]:
        components.extend(["k8s/namespaces", "k8s/rbac", "k8s/network-policies", "k8s/pod-security"])

    if "kafka" in config["services"]:
        components.append("k8s/kafka/strimzi")

    for platform in config["cicd_platforms"]:
        components.append(f"pipelines/{platform}")

    if "security" in config["services"]:
        components.extend(["security/opa-policies", "security/vault-config", "security"])

    if "monitoring" in config["services"]:
        components.extend([
            "monitoring/prometheus",
            "monitoring/grafana/dashboards",
            "monitoring/alerting",
            "monitoring/logging",
        ])

    # Environment tfvars
    components.append("infra/environments")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Generating project...", total=len(components))

        for component in components:
            progress.update(task, description=f"Generating {component}...")
            src = BASE_DIR / component
            if src.exists():
                # Copy all non-template files
                copy_static_files(src, output_dir / component)
                # Render any Jinja2 templates
                if any(src.glob("**/*.j2")):
                    render_templates(src, output_dir / component, context)
                else:
                    # Straight copy
                    for f in src.rglob("*"):
                        if f.is_file():
                            rel = f.relative_to(BASE_DIR)
                            dest = output_dir / rel
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copy2(f, dest)
            progress.advance(task)

    # Copy root files
    for root_file in ["Makefile", "requirements.txt", "README.md", ".gitignore"]:
        src = BASE_DIR / root_file
        if src.exists():
            shutil.copy2(src, output_dir / root_file)

    # Copy config
    config_src = BASE_DIR / "config"
    if config_src.exists():
        copy_static_files(config_src, output_dir / "config")

    # Copy docs
    docs_src = BASE_DIR / "docs"
    if docs_src.exists():
        copy_static_files(docs_src, output_dir / "docs")


# ============================================================
# Validation
# ============================================================

def validate_output(output_dir: Path) -> bool:
    """Validate the generated output directory."""
    errors = []
    warnings = []

    # Check essential directories exist
    essential_dirs = ["infra", "k8s", "monitoring", "security", "pipelines"]
    for d in essential_dirs:
        if not (output_dir / d).exists():
            warnings.append(f"Directory '{d}' not found (may be excluded by prompt)")

    # Check Terraform files are valid HCL (basic syntax)
    tf_files = list(output_dir.rglob("*.tf"))
    for tf_file in tf_files:
        content = tf_file.read_text()
        # Basic bracket matching
        if content.count("{") != content.count("}"):
            errors.append(f"Mismatched braces in {tf_file.relative_to(output_dir)}")

    # Check YAML files are valid
    yaml_files = list(output_dir.rglob("*.yaml")) + list(output_dir.rglob("*.yml"))
    for yaml_file in yaml_files:
        try:
            with open(yaml_file, "r") as f:
                yaml.safe_load(f)
        except yaml.YAMLError as e:
            errors.append(f"Invalid YAML in {yaml_file.relative_to(output_dir)}: {e}")

    # Report results
    if errors:
        console.print(Panel("\n".join(errors), title="❌ Errors", border_style="red"))
        return False

    if warnings:
        console.print(Panel("\n".join(warnings), title="⚠️  Warnings", border_style="yellow"))

    console.print(Panel("✅ All validations passed!", title="Validation", border_style="green"))
    return True


# ============================================================
# Display Helpers
# ============================================================

def display_config(config: dict[str, Any]):
    """Display the parsed configuration as a rich table."""
    table = Table(title="🤖 Parsed Configuration", show_header=True, header_style="bold cyan")
    table.add_column("Setting", style="bold")
    table.add_column("Value", style="green")

    table.add_row("Cloud Providers", ", ".join(config["cloud_providers"]))
    table.add_row("Services", ", ".join(config["services"]))
    table.add_row("CI/CD Platforms", ", ".join(config["cicd_platforms"]))
    table.add_row("Environments", ", ".join(config["environments"]))

    console.print(table)


def display_tree(output_dir: Path):
    """Display the generated project structure as a tree."""
    tree = Tree(f"📁 {output_dir.name}", guide_style="bold bright_blue")

    def add_to_tree(parent_tree, path, depth=0):
        if depth > 3:
            return
        entries = sorted(path.iterdir(), key=lambda e: (e.is_file(), e.name))
        for entry in entries:
            if entry.name.startswith("."):
                continue
            if entry.is_dir():
                branch = parent_tree.add(f"📁 {entry.name}")
                add_to_tree(branch, entry, depth + 1)
            else:
                icon = "📄"
                if entry.suffix == ".tf":
                    icon = "🟪"
                elif entry.suffix in (".yaml", ".yml"):
                    icon = "📘"
                elif entry.suffix == ".json":
                    icon = "📗"
                elif entry.name in ("Jenkinsfile", "Makefile"):
                    icon = "⚙️"
                parent_tree.add(f"{icon} {entry.name}")

    add_to_tree(tree, output_dir)
    console.print(tree)


# ============================================================
# CLI Commands
# ============================================================

@click.group()
@click.version_option(version="1.0.0", prog_name="AI DevOps Framework")
def cli():
    """🚀 AI DevOps Framework — Generate production-ready infrastructure from prompts."""
    pass


@cli.command()
@click.option("--prompt", "-p", required=True, help="Natural language prompt describing your infrastructure")
@click.option("--output", "-o", default="./output", help="Output directory for generated project")
@click.option("--config", "-c", default=None, help="Custom config file (YAML)")
@click.option("--dry-run", is_flag=True, help="Show what would be generated without creating files")
def generate(prompt: str, output: str, config: str, dry_run: bool):
    """Generate infrastructure from a natural language prompt."""
    console.print(Panel(
        f"[bold cyan]Prompt:[/bold cyan] {prompt}",
        title="🤖 AI DevOps Engine",
        border_style="bright_blue",
    ))

    # Parse prompt
    parsed = parse_prompt(prompt)
    display_config(parsed)

    # Load defaults
    defaults = load_defaults()
    if config:
        with open(config, "r") as f:
            custom = yaml.safe_load(f)
            defaults.update(custom)

    output_path = Path(output).resolve()

    if dry_run:
        console.print("\n[yellow]DRY RUN — No files will be created.[/yellow]")
        console.print(f"Output would be: {output_path}")
        return

    # Generate project
    console.print(f"\n[bold]Generating project → {output_path}[/bold]\n")
    generate_project(parsed, output_path, defaults)

    # Display result
    console.print()
    display_tree(output_path)

    console.print(Panel(
        f"[bold green]✅ Project generated successfully![/bold green]\n\n"
        f"Next steps:\n"
        f"  1. cd {output_path}\n"
        f"  2. Edit infra/environments/dev.tfvars\n"
        f"  3. make init ENV=dev\n"
        f"  4. make plan ENV=dev\n"
        f"  5. make apply ENV=dev",
        title="🎉 Done",
        border_style="green",
    ))


@cli.command()
@click.option("--dir", "-d", default="./output", help="Directory to validate")
def validate(dir: str):
    """Validate generated infrastructure code."""
    output_path = Path(dir).resolve()
    if not output_path.exists():
        console.print(f"[red]Error: Directory '{output_path}' does not exist.[/red]")
        sys.exit(1)

    console.print(Panel(
        f"Validating: {output_path}",
        title="🔍 Validation",
        border_style="cyan",
    ))

    success = validate_output(output_path)
    sys.exit(0 if success else 1)


@cli.command()
@click.option("--prompt", "-p", required=True, help="Prompt to analyze")
def analyze(prompt: str):
    """Analyze a prompt and show what would be generated (no files created)."""
    parsed = parse_prompt(prompt)
    display_config(parsed)


if __name__ == "__main__":
    cli()
