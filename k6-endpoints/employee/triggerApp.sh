export MONGO_URI="""FOR ATLAS - ATLAS CONNECTION STRING HERE ::: FOR DOCUMENTDB - DOCUMENTDB CONNECTION STRING HERE"""
pm2 start app.js --name employees_crud --node-args="--max-old-space-size=16382"
pm2 save
pm2 startup
