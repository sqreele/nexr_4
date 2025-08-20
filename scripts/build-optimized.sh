#!/bin/bash

# Optimized build script for PCMS with BuildKit features

set -euo pipefail

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
DOCKER_BUILDKIT=1
COMPOSE_DOCKER_CLI_BUILD=1
BUILDKIT_PROGRESS=plain

# Export BuildKit variables
export DOCKER_BUILDKIT COMPOSE_DOCKER_CLI_BUILD BUILDKIT_PROGRESS

# Function to print colored output
print_status() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

print_error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

# Function to check if BuildKit is available
check_buildkit() {
    if ! docker buildx version &>/dev/null; then
        print_error "Docker BuildKit is not available. Please update Docker."
        exit 1
    fi
    print_status "Docker BuildKit is available"
}

# Function to create and use buildx builder
setup_buildx() {
    local builder_name="pcms-builder"
    
    # Check if builder already exists
    if ! docker buildx ls | grep -q "$builder_name"; then
        print_status "Creating buildx builder: $builder_name"
        docker buildx create --name "$builder_name" --driver docker-container --use
    else
        print_status "Using existing buildx builder: $builder_name"
        docker buildx use "$builder_name"
    fi
    
    # Bootstrap builder
    docker buildx inspect --bootstrap
}

# Function to build with cache
build_with_cache() {
    local service=$1
    local dockerfile=$2
    local context=$3
    local target=${4:-}
    
    print_status "Building $service with advanced caching..."
    
    local cache_from=""
    local cache_to=""
    
    # Setup cache options
    if [[ -n "${DOCKER_REGISTRY:-}" ]]; then
        cache_from="--cache-from type=registry,ref=${DOCKER_REGISTRY}/${DOCKER_REPO:-pcms}/$service:buildcache"
        cache_to="--cache-to type=registry,ref=${DOCKER_REGISTRY}/${DOCKER_REPO:-pcms}/$service:buildcache,mode=max"
    else
        cache_from="--cache-from type=local,src=/tmp/.buildx-cache-$service"
        cache_to="--cache-to type=local,dest=/tmp/.buildx-cache-$service,mode=max"
    fi
    
    # Build command with all optimizations
    local build_cmd="docker buildx build \
        --platform linux/amd64 \
        --file $dockerfile \
        --build-arg BUILDKIT_INLINE_CACHE=1 \
        $cache_from \
        $cache_to \
        --progress plain"
    
    # Add target if specified
    if [[ -n "$target" ]]; then
        build_cmd="$build_cmd --target $target"
    fi
    
    # Add build args from environment
    if [[ -f .env ]]; then
        while IFS='=' read -r key value; do
            if [[ ! "$key" =~ ^#.*$ ]] && [[ -n "$key" ]]; then
                build_cmd="$build_cmd --build-arg $key=\"$value\""
            fi
        done < .env
    fi
    
    # Add output
    build_cmd="$build_cmd --output type=docker --tag ${DOCKER_REGISTRY:-local}/${DOCKER_REPO:-pcms}/$service:${VERSION:-latest} $context"
    
    # Execute build
    eval $build_cmd
}

# Function to build all services in parallel
build_all_parallel() {
    print_status "Building all services in parallel..."
    
    # Build frontend
    build_with_cache "frontend" "./frontend/Lastnext/Dockerfile.improved" "./frontend/Lastnext" "runner" &
    local frontend_pid=$!
    
    # Build backend
    build_with_cache "backend" "./backend/myLubd/Dockerfile.improved" "./backend/myLubd" "runtime" &
    local backend_pid=$!
    
    # Wait for all builds to complete
    local failed=0
    
    if ! wait $frontend_pid; then
        print_error "Frontend build failed"
        failed=1
    else
        print_status "Frontend build completed"
    fi
    
    if ! wait $backend_pid; then
        print_error "Backend build failed"
        failed=1
    else
        print_status "Backend build completed"
    fi
    
    return $failed
}

# Function to optimize images
optimize_images() {
    print_status "Optimizing built images..."
    
    # Run dive to analyze image layers (if installed)
    if command -v dive &>/dev/null; then
        print_status "Analyzing frontend image with dive..."
        dive "${DOCKER_REGISTRY:-local}/${DOCKER_REPO:-pcms}/frontend:${VERSION:-latest}" --ci || true
        
        print_status "Analyzing backend image with dive..."
        dive "${DOCKER_REGISTRY:-local}/${DOCKER_REPO:-pcms}/backend:${VERSION:-latest}" --ci || true
    fi
    
    # Show image sizes
    print_status "Image sizes:"
    docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}" | grep -E "(REPOSITORY|${DOCKER_REPO:-pcms})"
}

# Function to run security scan
security_scan() {
    print_status "Running security scans..."
    
    # Run trivy if installed
    if command -v trivy &>/dev/null; then
        print_status "Scanning frontend with trivy..."
        trivy image "${DOCKER_REGISTRY:-local}/${DOCKER_REPO:-pcms}/frontend:${VERSION:-latest}"
        
        print_status "Scanning backend with trivy..."
        trivy image "${DOCKER_REGISTRY:-local}/${DOCKER_REPO:-pcms}/backend:${VERSION:-latest}"
    else
        print_warning "Trivy not installed, skipping security scan"
    fi
}

# Function to push images
push_images() {
    if [[ -z "${DOCKER_REGISTRY:-}" ]]; then
        print_warning "No registry configured, skipping push"
        return
    fi
    
    print_status "Pushing images to registry..."
    
    docker push "${DOCKER_REGISTRY}/${DOCKER_REPO:-pcms}/frontend:${VERSION:-latest}"
    docker push "${DOCKER_REGISTRY}/${DOCKER_REPO:-pcms}/backend:${VERSION:-latest}"
    
    # Push cache layers
    docker push "${DOCKER_REGISTRY}/${DOCKER_REPO:-pcms}/frontend:buildcache"
    docker push "${DOCKER_REGISTRY}/${DOCKER_REPO:-pcms}/backend:buildcache"
}

# Main execution
main() {
    print_status "Starting optimized build process..."
    
    # Parse arguments
    local push=false
    local scan=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --push)
                push=true
                shift
                ;;
            --scan)
                scan=true
                shift
                ;;
            --help)
                echo "Usage: $0 [--push] [--scan]"
                echo "  --push  Push images to registry after build"
                echo "  --scan  Run security scan after build"
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                exit 1
                ;;
        esac
    done
    
    # Load environment
    if [[ -f .env ]]; then
        print_status "Loading environment from .env"
        set -a
        source .env
        set +a
    fi
    
    # Setup
    check_buildkit
    setup_buildx
    
    # Build
    if build_all_parallel; then
        print_status "Build completed successfully"
        
        # Optimize
        optimize_images
        
        # Security scan
        if [[ "$scan" == true ]]; then
            security_scan
        fi
        
        # Push
        if [[ "$push" == true ]]; then
            push_images
        fi
        
        print_status "Build process completed!"
    else
        print_error "Build failed"
        exit 1
    fi
}

# Run main
main "$@"