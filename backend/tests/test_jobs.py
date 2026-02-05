"""
Tests for job endpoints
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_job(client: AsyncClient):
    """Test creating a new job."""
    response = await client.post(
        "/api/v1/jobs/",
        json={"name": "Test Job"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Job"
    assert data["status"] == "pending"
    assert "id" in data


@pytest.mark.asyncio
async def test_get_job(client: AsyncClient):
    """Test getting a job by ID."""
    # First create a job
    create_response = await client.post(
        "/api/v1/jobs/",
        json={"name": "Test Job"}
    )
    job_id = create_response.json()["id"]
    
    # Then get it
    response = await client.get(f"/api/v1/jobs/{job_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == job_id
    assert data["name"] == "Test Job"


@pytest.mark.asyncio
async def test_get_job_not_found(client: AsyncClient):
    """Test getting a non-existent job."""
    response = await client.get("/api/v1/jobs/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_jobs(client: AsyncClient):
    """Test listing all jobs."""
    # Create a few jobs
    await client.post("/api/v1/jobs/", json={"name": "Job 1"})
    await client.post("/api/v1/jobs/", json={"name": "Job 2"})
    
    response = await client.get("/api/v1/jobs/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2


@pytest.mark.asyncio
async def test_update_job(client: AsyncClient):
    """Test updating a job."""
    # Create a job
    create_response = await client.post(
        "/api/v1/jobs/",
        json={"name": "Original Name"}
    )
    job_id = create_response.json()["id"]
    
    # Update it
    response = await client.patch(
        f"/api/v1/jobs/{job_id}",
        json={"name": "Updated Name"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"


@pytest.mark.asyncio
async def test_delete_job(client: AsyncClient):
    """Test deleting a job."""
    # Create a job
    create_response = await client.post(
        "/api/v1/jobs/",
        json={"name": "To Delete"}
    )
    job_id = create_response.json()["id"]
    
    # Delete it
    response = await client.delete(f"/api/v1/jobs/{job_id}")
    assert response.status_code == 204
    
    # Verify it's gone
    get_response = await client.get(f"/api/v1/jobs/{job_id}")
    assert get_response.status_code == 404
