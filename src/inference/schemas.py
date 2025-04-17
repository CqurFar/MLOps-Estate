from pydantic import BaseModel, Field


class Apartment(BaseModel):
    geo_lat: float = Field(..., ge=0, description='Latitude')
    geo_lon: float = Field(..., ge=0, description='Longitude')
    building_type: int = Field(
        ...,
        ge=0,
        le=5,
        description='Facade type. 0 - Other. 1 - Panel. 2 - Monolithic. 3 - Brick. 4 - Blocky. 5 - Wooden',
    )
    level: int = Field(..., ge=1, description='Apartment floor')
    levels: int = Field(..., ge=1, description='Number of storeys')
    area: float = Field(..., ge=0, description='Total area')
    kitchen_area: float = Field(..., ge=0, description='Kitchen area')
    object_type: int = Field(
        ..., ge=0, le=5, description='Apartment type. 1 - Secondary real estate market; 2 - New building'
    )
    year: int = Field(..., ge=2018, description='Year of publication')
    month: int = Field(..., ge=1, le=12, description='Month of publication')
    level_to_levels: float = Field(..., ge=0, description='Apartment floor in relation to total number of floors')
    area_to_rooms: float = Field(..., ge=0, description='Average size of room in the apartment')
