pipeline {
  agent any
  options { disableConcurrentBuilds() }
  triggers { pollSCM('H/5 * * * *') }
  stages {
    stage('Construcción') {
      steps {
        sh '''
          mkdir -p reportes
          rm -f reportes/zap.html reportes/auditoria.json
          git rev-parse HEAD > reportes/commit.txt
          docker build -t parcial3:$BUILD_NUMBER .
          docker run --rm parcial3:$BUILD_NUMBER python -c "import app"
        '''
      }
    }
    stage('Aplicación temporal') {
      steps {
        sh '''
          docker run -d --name prueba-p3 --network red-p3 parcial3:$BUILD_NUMBER
          docker run --rm --network red-p3 curlimages/curl \
            --retry 12 --retry-connrefused --retry-delay 2 -fsS \
            'http://prueba-p3:5000/hello?name=Kali'
        '''
      }
    }
    stage('ZAP pasivo') {
      steps {
        sh '''
          docker create --name zap-p3 --network red-p3 \
            ghcr.io/zaproxy/zaproxy:stable bash -c \
            'mkdir -p /zap/wrk && zap-baseline.py -t http://prueba-p3:5000/hello -r zap.html'
          docker start zap-p3
          rc=$(docker wait zap-p3)
          docker logs zap-p3
          docker cp zap-p3:/zap/wrk/zap.html reportes/zap.html
          case "$rc" in 0|2) ;; *) exit 1 ;; esac
        '''
      }
    }
    stage('Auditoría de dependencias') {
      steps {
        sh '''
          docker create --name audit-p3 python:3.12-slim sh -ec \
            'pip install -q pip-audit && pip-audit -r /tmp/req -f json -o /tmp/audit.json'
          docker cp requirements.txt audit-p3:/tmp/req
          docker start audit-p3
          rc=$(docker wait audit-p3)
          docker logs audit-p3
          docker cp audit-p3:/tmp/audit.json reportes/auditoria.json
          test "$rc" = 0
        '''
      }
    }
    stage('Pruebas') {
      steps { sh 'docker run --rm parcial3:$BUILD_NUMBER python -m unittest -v' }
    }
    stage('Despliegue') {
      steps {
        input '¿Revisaste las alertas en consola y autorizas desplegar esta versión?'
        sh '''
          docker rm -f app-p3 2>/dev/null || true
          docker run -d --name app-p3 --network red-p3 --restart unless-stopped \
            -p 127.0.0.1:5000:5000 parcial3:$BUILD_NUMBER
          docker run --rm --network red-p3 curlimages/curl \
            --retry 12 --retry-connrefused --retry-delay 2 -fsS \
            'http://app-p3:5000/hello?name=Kali'
        '''
      }
    }
  }
  post {
    always {
      archiveArtifacts artifacts: 'reportes/*', allowEmptyArchive: true
      sh 'docker rm -f prueba-p3 zap-p3 audit-p3 2>/dev/null || true'
    }
  }
}
