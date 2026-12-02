pipeline {
    agent any

    stages {
        stage('Build') {
            steps {
                echo 'Construyendo imagen Docker de la aplicacion vulnerable...'
                sh 'docker build -t flask-vulnerable:latest .'
            }
        }

        stage('Test') {
            steps {
                echo 'Ejecutando pruebas unitarias...'
                sh 'python3 -m unittest test_app.py'
            }
        }

        stage('Analyze') {
            steps {
                echo 'Ejecutando analisis estatico SAST con SonarQube...'
                withSonarQubeEnv('sonarqube') {
                    sh '''
                    docker run --rm --network host \
                      -v $(pwd):/usr/src \
                      sonarsource/sonar-scanner-cli \
                      -Dsonar.projectKey=flask-vulnerable \
                      -Dsonar.sources=. \
                      -Dsonar.host.url=http://localhost:9000 \
                      -Dsonar.login=$SONAR_AUTH_TOKEN
                    '''
                }
            }
        }

        stage('Deploy') {
            steps {
                echo 'Desplegando aplicacion de prueba en puerto 5000 para escaneo DAST...'
                sh 'docker rm -f app-vulnerable || true'
                sh 'docker run -d --name app-vulnerable -p 5000:5000 flask-vulnerable:latest'
                sh 'sleep 5'
            }
        }

        stage('Security Test') {
            steps {
                echo '1. Ejecutando OWASP Dependency-Check (SCA)...'
                sh '''
                mkdir -p dependency-check-report
                chmod 777 dependency-check-report
                docker run --rm \
                  -v $(pwd):/src \
                  -v $(pwd)/dependency-check-report:/report \
                  owasp/dependency-check:latest \
                  --scan /src --format ALL --out /report --project "flask-vulnerable" --nvdApiKey DF452DB6-3720-4644-85F4-F693458DF81B || true
                '''
                dependencyCheckPublisher pattern: 'dependency-check-report/dependency-check-report.xml'

                echo '2. Ejecutando OWASP ZAP Baseline Scan (DAST)...'
                sh '''
                mkdir -p zap-report
                chmod 777 zap-report
                docker run --rm --network host \
                  -v $(pwd)/zap-report:/zap/wrk:rw \
                  ghcr.io/zaproxy/zaproxy:stable \
                  zap-baseline.py -t http://localhost:5000/hello?name=TEST -r zap_report.html || true
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'zap-report/zap_report.html, dependency-check-report/*', allowEmptyArchive: true
        }
    }
}
