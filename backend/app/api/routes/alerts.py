"""Alert API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_alert_service, get_user_service
from app.services.alert_service import AlertService
from app.services.user_service import UserService
from app.schemas.alert import AlertCreate, AlertListResponse, AlertResponse

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.post("", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
async def create_alert(
    alert_create: AlertCreate,
    alert_service: AlertService = Depends(get_alert_service),
    user_service: UserService = Depends(get_user_service),
) -> AlertResponse:
    """Create a new price alert."""
    user = await user_service.get_user(alert_create.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {alert_create.user_id} not found",
        )
    
    alert = await alert_service.create_alert(alert_create)
    return alert


@router.get("/user/{user_id}", response_model=AlertListResponse)
async def get_user_alerts(
    user_id: int,
    sent: Annotated[bool | None, Query()] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    alert_service: AlertService = Depends(get_alert_service),
) -> AlertListResponse:
    """Get alerts for a user."""
    alerts = await alert_service.get_user_alerts(user_id, sent=sent, offset=offset, limit=limit)
    total = len(alerts)
    
    return AlertListResponse(
        items=alerts,
        total=total,
        offset=offset,
        limit=limit,
    )


@router.get("/gift/{gift_id}", response_model=AlertListResponse)
async def get_gift_alerts(
    gift_id: int,
    sent: Annotated[bool | None, Query()] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    alert_service: AlertService = Depends(get_alert_service),
) -> AlertListResponse:
    """Get alerts for a gift."""
    alerts = await alert_service.alert_repo.get_gift_alerts(gift_id, sent=sent, offset=offset, limit=limit)
    total = len(alerts)
    
    return AlertListResponse(
        items=alerts,
        total=total,
        offset=offset,
        limit=limit,
    )


@router.get("/pending", response_model=AlertListResponse)
async def get_pending_alerts(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    alert_service: AlertService = Depends(get_alert_service),
) -> AlertListResponse:
    """Get all pending (not sent) alerts."""
    alerts = await alert_service.get_pending_alerts(offset=offset, limit=limit)
    total = len(alerts)
    
    return AlertListResponse(
        items=alerts,
        total=total,
        offset=offset,
        limit=limit,
    )


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_alert(
    alert_id: int,
    user_id: Annotated[int, Query()],
    alert_service: AlertService = Depends(get_alert_service),
) -> None:
    """Delete an alert for a user."""
    deleted = await alert_service.delete_alert(user_id, alert_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert {alert_id} not found or does not belong to user {user_id}",
        )


@router.patch("/{alert_id}/mark-sent", response_model=AlertResponse)
async def mark_alert_as_sent(
    alert_id: int,
    alert_service: AlertService = Depends(get_alert_service),
) -> AlertResponse:
    """Mark an alert as sent."""
    try:
        alert = await alert_service.alert_repo.mark_as_sent(alert_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    
    return alert
