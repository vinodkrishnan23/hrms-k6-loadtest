export MONGO_URI="""FOR ATLAS - ATLAS CONNECTION STRING HERE ::: FOR DOCUMENTDB - DOCUMENTDB CONNECTION STRING HERE"""
pm2 start ./app.js --name profiles_crud --node-args="--max-old-space-size=8192"
pm2 save
pm2 startup
