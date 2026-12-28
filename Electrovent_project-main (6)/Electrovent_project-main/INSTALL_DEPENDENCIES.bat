@echo off
echo Installing Python Dependencies...
echo.
python -m pip install --upgrade pip
python -m pip install PyJWT flask-cors flask-jwt-extended werkzeug
echo.
echo Installation complete!
echo Press any key to continue...
pause
