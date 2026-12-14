from marshmallow import Schema, fields, validate, validates_schema, ValidationError
from src.core.models.wifi_sample import WiFiSample


class PredictionSchema(Schema):
    
    real_room = fields.Str(required=True, validate=validate.Length(min=1, max=32))
    kalman_prediction_id = fields.Integer(required=False, allow_none=True)
    median_prediction_id = fields.Integer(required=False, allow_none=True)
    mean_prediction_id = fields.Integer(required=False, allow_none=True)
    ninguno_prediction_id = fields.Integer(required=False, allow_none=True)
    
    
    @validates_schema
    def validate_real_room(self, data, **kwargs):

        rooms = WiFiSample.get_rooms()
        room = data.get("real_room")
        
        if room not in rooms:
            raise ValidationError(
                "La sala elegida debe ser una presente entre las muestras", 
                field_name="real_room"
            )
            
    
prediction_schema = PredictionSchema()