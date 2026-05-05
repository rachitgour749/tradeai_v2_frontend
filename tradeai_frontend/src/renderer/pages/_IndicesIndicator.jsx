import { Container, Row } from '@nextui-org/react'
import Indicators from '../component/dashboard/indicators'

function IndicesIndicator({ children }) {

    return (
        <div className='px-6'>
            <div className='flex justify-between'>
                <Indicators />
            </div>
            {children}
        </div>
    )
}

export default IndicesIndicator
