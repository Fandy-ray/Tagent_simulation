'use client'

import { useState } from 'react'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from '@/components/ui/collapsible'
import { Database, Server, ChevronDown } from 'lucide-react'
import { ConnectionError } from '@/lib/types/config'
import { useTranslation } from '@/lib/hooks/use-translation'

interface ConnectionErrorOverlayProps {
  error: ConnectionError
  onRetry: () => void
}

export function ConnectionErrorOverlay({
  error,
  onRetry,
}: ConnectionErrorOverlayProps) {
  const { t } = useTranslation()
  const [showDetails, setShowDetails] = useState(false)
  const isApiError = error.type === 'api-unreachable'

  return (
    <div
      className="fixed inset-0 bg-background z-50 flex items-center justify-center p-4"
      role="alert"
      aria-live="assertive"
      aria-atomic="true"
    >
      <Card className="max-h-[calc(100dvh_-_2rem)] max-w-2xl w-full overflow-y-auto p-8 space-y-6">
        {/* Error icon and title */}
        <div className="flex items-center gap-4">
          {isApiError ? (
            <Server className="w-12 h-12 text-destructive" aria-hidden="true" />
          ) : (
            <Database className="w-12 h-12 text-destructive" aria-hidden="true" />
          )}
          <div>
            <h1 className="text-2xl font-bold" id="error-title">
              {isApiError
                ? t('connectionErrors.apiTitle')
                : t('connectionErrors.dbTitle')}
            </h1>
            <p className="text-muted-foreground">
              {isApiError
                ? t('connectionErrors.apiDesc')
                : t('connectionErrors.dbDesc')}
            </p>
          </div>
        </div>

        {/* Troubleshooting instructions */}
        <div className="space-y-4 border-l-4 border-primary pl-4">
          <h2 className="font-semibold">{t('connectionErrors.troubleshooting')}</h2>
          <ul className="list-disc list-inside space-y-2 text-sm">
            {isApiError ? (
              <>
                <li>{t('connectionErrors.apiUnreachable1')}</li>
                <li>{t('connectionErrors.apiUnreachable2')}</li>
                <li>{t('connectionErrors.apiUnreachable3')}</li>
              </>
            ) : (
              <>
                <li>{t('connectionErrors.dbFailed1')}</li>
                <li>{t('connectionErrors.dbFailed2')}</li>
                <li>{t('connectionErrors.dbFailed3')}</li>
              </>
            )}
          </ul>

          <h2 className="font-semibold mt-4">{t('connectionErrors.quickFixes')}</h2>
          {isApiError ? (
            <div className="space-y-2 text-sm bg-muted p-4 rounded">
              <p className="font-medium">{t('connectionErrors.frontendEnvironment')}</p>
              <p>{t('connectionErrors.localDevLabel')} <code>notebook-lite/frontend/</code></p>
              <p>Bash</p>
              <pre className="overflow-x-auto rounded bg-background p-2 text-xs">
                <code>{`export HOSTNAME=127.0.0.1
export API_URL=http://localhost:8502
export INTERNAL_API_URL=http://127.0.0.1:5055
npm run build && npm start`}</code>
              </pre>
              <details>
                <summary className="cursor-pointer">PowerShell</summary>
                <pre className="mt-2 overflow-x-auto rounded bg-background p-2 text-xs">
                  <code>{`$env:HOSTNAME = '127.0.0.1'
$env:API_URL = 'http://localhost:8502'
$env:INTERNAL_API_URL = 'http://127.0.0.1:5055'
npm.cmd run build
if ($LASTEXITCODE -eq 0) { npm.cmd start }`}</code>
                </pre>
              </details>
            </div>
          ) : (
            <div className="space-y-2 text-sm bg-muted p-4 rounded">
              <p className="font-medium">{t('connectionErrors.checkStorage')}</p>
              <code>ON_DATA_DIR</code>
            </div>
          )}
        </div>

        <p className="text-sm">
          {t('connectionErrors.seeDocumentation')} <code>knowlegebase/notebook/overview.md</code>
        </p>

        {/* Collapsible technical details */}
        {error.details && (
          <Collapsible open={showDetails} onOpenChange={setShowDetails}>
            <CollapsibleTrigger asChild>
              <Button variant="ghost" size="sm" className="w-full justify-between">
                <span>{t('connectionErrors.showTechnical')}</span>
                <ChevronDown
                  className={`w-4 h-4 transition-transform ${
                    showDetails ? 'rotate-180' : ''
                  }`}
                />
              </Button>
            </CollapsibleTrigger>
            <CollapsibleContent className="pt-4">
              <div className="space-y-2 text-sm bg-muted p-4 rounded font-mono">
                {error.details.attemptedUrl && (
                  <div>
                    <strong>{t('connectionErrors.attemptedUrl')}:</strong> {error.details.attemptedUrl}
                  </div>
                )}
                {error.details.message && (
                  <div>
                    <strong>{t('connectionErrors.message')}:</strong> {error.details.message}
                  </div>
                )}
                {error.details.technicalMessage && (
                  <div>
                    <strong>{t('connectionErrors.technicalDetails')}:</strong>{' '}
                    {error.details.technicalMessage}
                  </div>
                )}
                {error.details.stack && (
                  <div>
                    <strong>{t('connectionErrors.stackTrace')}:</strong>
                    <pre className="mt-2 overflow-x-auto text-xs">
                      {error.details.stack}
                    </pre>
                  </div>
                )}
              </div>
            </CollapsibleContent>
          </Collapsible>
        )}

        {/* Retry button */}
        <div className="pt-4 border-t">
          <Button onClick={onRetry} className="w-full" size="lg">
            {t('connectionErrors.retryLabel')}
          </Button>
          <p className="text-xs text-muted-foreground text-center mt-2">
            {t('connectionErrors.retryHint')}
          </p>
        </div>
      </Card>
    </div>
  )
}
