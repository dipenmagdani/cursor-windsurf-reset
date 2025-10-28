#!/usr/bin/env python3
"""
Cursor & Windsurf Reset Tool - Python Terminal Version
A tool for resetting Cursor and Windsurf application data.
"""

import click
import sys
import os
from pathlib import Path

from src.config import Config
from src.cleaner import CleanerEngine
from src.utils import setup_logging, format_size
from src.discovery import AppDiscovery

__version__ = "1.0.0"

@click.group(invoke_without_command=True)
@click.option('--config', '-c', help='Configuration file path')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
@click.option('--dry-run', is_flag=True, help='Preview actions without making changes')
@click.option('--version', is_flag=True, help='Show version information')
@click.pass_context
def cli(ctx, config, verbose, dry_run, version):
    """Cursor & Windsurf Data Reset Tool - Python Terminal Version"""
    
    if version:
        click.echo(f"Cursor & Windsurf Data Reset Tool {__version__} (Python)")
        click.echo("Built with Python and Click framework")
        return
    
    # Setup logging
    setup_logging(verbose)
    
    # Load configuration
    cfg = Config.load(config)
    
    # Create context object
    ctx.ensure_object(dict)
    ctx.obj['config'] = cfg
    ctx.obj['verbose'] = verbose
    ctx.obj['dry_run'] = dry_run
    
    # If no subcommand is provided, run interactive mode
    if ctx.invoked_subcommand is None:
        interactive_mode(cfg, verbose, dry_run)

def interactive_mode(config, verbose, dry_run):
    """Run the tool in interactive mode"""
    click.echo("🧹 Cursor & Windsurf Data Reset Tool")
    click.echo("=" * 55)
    click.echo("⚠️  IMPORTANT: This tool will modify application data.")
    click.echo("   Always backup your important work before proceeding.")
    click.echo("   Use this tool responsibly and in accordance with application ToS.")
    click.echo()
    
    # Initialize components
    discovery = AppDiscovery(config)
    cleaner = CleanerEngine(config, dry_run, verbose)
    
    # Discover applications
    click.echo("🔍 Discovering applications...")
    apps = discovery.discover_apps()
    
    if not apps:
        click.echo("❌ No supported applications found.")
        return
    
    # Display found applications
    click.echo("\n📱 Found applications:")
    available_apps = []
    for i, (app_name, app_info) in enumerate(apps.items(), 1):
        if app_info['found']:
            status = "🔴 Running" if app_info['running'] else "✅ Ready"
            size = format_size(app_info['size'])
            click.echo(f"  {i}. {app_info['display_name']} - {status} ({size})")
            available_apps.append((app_name, app_info))
        else:
            click.echo(f"  -. {app_info['display_name']} - ❌ Not found")
    
    if not available_apps:
        click.echo("❌ No applications available for cleaning.")
        return
    
    # Get user selection
    click.echo(f"\n  0. Exit")
    
    while True:
        try:
            choice = click.prompt("\nSelect application to clean (number)", type=int)
            
            if choice == 0:
                return
            
            if 1 <= choice <= len(available_apps):
                app_name, app_info = available_apps[choice - 1]
                break
            else:
                click.echo("❌ Invalid choice. Please try again.")
        except (ValueError, click.Abort):
            click.echo("❌ Invalid input. Please enter a number.")
    
    # Check if app is running
    if app_info['running']:
        click.echo(f"❌ {app_info['display_name']} is currently running. Please close it first.")
        return
    

    
    # Confirm operation
    if not dry_run:
        click.echo(f"\n⚠️  You are about to clean data for: {app_info['display_name']}")
        click.echo("This will:")
        click.echo("  • Reset machine/device IDs")
        click.echo("  • Clear account-specific database records")
        click.echo("  • Remove cached workspace data")
        click.echo("  • Create backups of all modified files")
        

        
        if not click.confirm("\nAre you sure you want to proceed?"):
            click.echo("Operation cancelled.")
            return
    
    # Perform cleanup
    click.echo(f"\n🧹 Starting cleanup for {app_info['display_name']}...")
    
    try:
        success = cleaner.clean_application(app_name, app_info)
        
        if success:
            click.echo(f"✅ Successfully cleaned {app_info['display_name']}")
            click.echo(f"📁 Backups saved to: {cleaner.get_backup_directory()}")
            click.echo("\nYou can now launch the application and log in with different accounts.")
        else:
            click.echo(f"❌ Failed to clean {app_info['display_name']}")
    
    except KeyboardInterrupt:
        click.echo("\n❌ Operation cancelled by user.")
    except Exception as e:
        click.echo(f"❌ Error during cleanup: {e}")

@cli.command()
@click.pass_context
def discover(ctx):
    """Discover and list available applications"""
    config = ctx.obj['config']
    
    discovery = AppDiscovery(config)
    apps = discovery.discover_apps()
    
    click.echo("=== Application Discovery ===")
    
    for app_name, app_info in apps.items():
        if app_info['found']:
            status = "Running" if app_info['running'] else "Not running"
            size = format_size(app_info['size'])
            click.echo(f"{app_info['display_name']}: Found at {app_info['path']}")
            click.echo(f"  {status}")
            click.echo(f"  💾 Size: {size}")
        else:
            click.echo(f"{app_info['display_name']}: Not found")



@cli.command()
@click.argument('app_name')
@click.option('--no-confirm', is_flag=True, help='Skip confirmation prompts')
@click.pass_context
def clean(ctx, app_name, no_confirm):
    """Clean specific application data"""
    config = ctx.obj['config']
    dry_run = ctx.obj['dry_run']
    verbose = ctx.obj['verbose']
    
    discovery = AppDiscovery(config)
    apps = discovery.discover_apps()
    
    if app_name not in apps:
        click.echo(f"❌ Application '{app_name}' not found or not supported.")
        return
    
    app_info = apps[app_name]
    
    if not app_info['found']:
        click.echo(f"❌ {app_info['display_name']} is not installed.")
        return
    
    if app_info['running']:
        click.echo(f"❌ {app_info['display_name']} is currently running. Please close it first.")
        return
    

    
    # Confirm operation
    if not no_confirm and not dry_run:
        if not click.confirm(f"Are you sure you want to clean {app_info['display_name']}?"):
            click.echo("Operation cancelled.")
            return
    
    # Perform cleanup
    cleaner = CleanerEngine(config, dry_run, verbose)
    
    try:
        success = cleaner.clean_application(app_name, app_info)
        
        if success:
            click.echo(f"✅ Successfully cleaned {app_info['display_name']}")

        else:
            click.echo(f"❌ Failed to clean {app_info['display_name']}")
    
    except Exception as e:
        click.echo(f"❌ Error during cleanup: {e}")

@cli.command()
@click.pass_context
def clean_all(ctx):
    """Clean all found applications"""
    config = ctx.obj['config']
    dry_run = ctx.obj['dry_run']
    verbose = ctx.obj['verbose']
    
    discovery = AppDiscovery(config)
    apps = discovery.discover_apps()
    
    # Filter available apps
    available_apps = {name: info for name, info in apps.items() 
                     if info['found'] and not info['running']}
    
    if not available_apps:
        click.echo("❌ No applications available for cleaning.")
        return
    

    
    # Confirm operation
    if not dry_run:
        click.echo(f"You are about to clean {len(available_apps)} applications:")
        for name, info in available_apps.items():
            click.echo(f"  • {info['display_name']}")
        

        
        if not click.confirm("\nAre you sure you want to proceed?"):
            click.echo("Operation cancelled.")
            return
    
    # Perform cleanup
    cleaner = CleanerEngine(config, dry_run, verbose)
    
    success_count = 0
    for app_name, app_info in available_apps.items():
        click.echo(f"\n🧹 Cleaning {app_info['display_name']}...")
        
        try:
            if cleaner.clean_application(app_name, app_info):
                click.echo(f"✅ Successfully cleaned {app_info['display_name']}")
                success_count += 1
            else:
                click.echo(f"❌ Failed to clean {app_info['display_name']}")
        except Exception as e:
            click.echo(f"❌ Error cleaning {app_info['display_name']}: {e}")
    
    click.echo(f"\n===== Cleaning Summary =====")
    click.echo(f"✅ Successfully cleaned {success_count}/{len(available_apps)} applications")
    if success_count > 0:
        click.echo(f"📁 Backups saved to: {cleaner.get_backup_directory()}")

if __name__ == '__main__':
    cli()